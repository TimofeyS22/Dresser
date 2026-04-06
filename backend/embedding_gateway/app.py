"""
Embedding Gateway — standalone FastAPI service for fashion embeddings.

Loads Marqo-FashionSigLIP (or Fashion-CLIP fallback) once at startup and
exposes /embed/text and /embed/image endpoints for the rest of the platform.
"""
from __future__ import annotations

import hashlib
import io
import logging
import os
from contextlib import asynccontextmanager

import httpx
import torch
from fastapi import FastAPI, HTTPException
from PIL import Image
from pydantic import BaseModel

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("embedding_gateway")

MODEL_NAME = os.getenv("EMBEDDING_MODEL", "Marqo/marqo-fashionSigLIP")
FALLBACK_MODEL = "patrickjohncyh/fashion-clip"

_state: dict = {}


def _load_model():
    device = "cuda" if torch.cuda.is_available() else "cpu"

    # Try FashionSigLIP via open_clip (HuggingFace hub)
    try:
        import open_clip

        hf_id = f"hf-hub:{MODEL_NAME}"
        logger.info("Loading FashionSigLIP: %s on %s", hf_id, device)
        model, _, preprocess_val = open_clip.create_model_and_transforms(hf_id, device=device)

        try:
            tokenizer = open_clip.get_tokenizer(hf_id)
        except Exception:
            logger.info("Default tokenizer resolution failed, loading from local snapshot")
            from huggingface_hub import try_to_load_from_cache, scan_cache_dir
            from open_clip.tokenizer import HFTokenizer
            local_path = None
            for repo in scan_cache_dir().repos:
                if repo.repo_id == MODEL_NAME:
                    for rev in repo.revisions:
                        local_path = str(rev.snapshot_path)
                        break
                    break
            if local_path is None:
                raise RuntimeError(f"Cannot find local snapshot for {MODEL_NAME}")
            logger.info("Using tokenizer from: %s", local_path)
            tokenizer = HFTokenizer(local_path, context_length=64)

        _state.update(
            model=model.eval(),
            preprocess=preprocess_val,
            tokenizer=tokenizer,
            device=device,
            dim=768,
            backend="open_clip",
        )
        logger.info("FashionSigLIP ready (dim=768, device=%s)", device)
        return
    except Exception:
        logger.warning("FashionSigLIP failed, trying Fashion-CLIP", exc_info=True)

    # Fallback to Fashion-CLIP via transformers
    from transformers import CLIPModel, CLIPProcessor, CLIPTokenizerFast

    logger.info("Loading Fashion-CLIP fallback: %s", FALLBACK_MODEL)
    model = CLIPModel.from_pretrained(FALLBACK_MODEL).to(device).eval()
    processor = CLIPProcessor.from_pretrained(FALLBACK_MODEL)
    tokenizer = CLIPTokenizerFast.from_pretrained(FALLBACK_MODEL)
    _state.update(
        model=model,
        preprocess=processor,
        tokenizer=tokenizer,
        device=device,
        dim=512,
        backend="transformers",
    )
    logger.info("Fashion-CLIP ready (dim=512, device=%s)", device)


@asynccontextmanager
async def lifespan(app: FastAPI):
    _load_model()
    yield


app = FastAPI(title="Dresser Embedding Gateway", lifespan=lifespan)


class TextRequest(BaseModel):
    text: str


class ImageRequest(BaseModel):
    image_url: str


class EmbeddingResponse(BaseModel):
    embedding: list[float]
    dim: int
    model: str


@app.get("/health")
async def health():
    if "model" not in _state:
        raise HTTPException(503, "Model not loaded")
    return {"status": "ok", "dim": _state["dim"], "backend": _state["backend"]}


@app.post("/embed/text", response_model=EmbeddingResponse)
async def embed_text(body: TextRequest):
    if "model" not in _state:
        raise HTTPException(503, "Model not loaded")

    text = body.text.strip()
    if not text:
        raise HTTPException(400, "Empty text")

    device = _state["device"]

    if _state["backend"] == "open_clip":
        tokens = _state["tokenizer"]([text]).to(device)
        with torch.no_grad():
            emb = _state["model"].encode_text(tokens)
            emb = emb / emb.norm(p=2, dim=-1, keepdim=True)
    else:
        inputs = _state["tokenizer"](
            text, return_tensors="pt", padding=True, truncation=True, max_length=77
        ).to(device)
        with torch.no_grad():
            text_out = _state["model"].text_model(
                input_ids=inputs["input_ids"],
                attention_mask=inputs["attention_mask"],
            )
            emb = _state["model"].text_projection(text_out.pooler_output)
            emb = emb / emb.norm(p=2, dim=-1, keepdim=True)

    vector = emb.squeeze().cpu().tolist()
    return EmbeddingResponse(
        embedding=vector,
        dim=_state["dim"],
        model=MODEL_NAME if _state["backend"] == "open_clip" else FALLBACK_MODEL,
    )


@app.post("/embed/image", response_model=EmbeddingResponse)
async def embed_image(body: ImageRequest):
    if "model" not in _state:
        raise HTTPException(503, "Model not loaded")

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(body.image_url)
            resp.raise_for_status()
        image = Image.open(io.BytesIO(resp.content)).convert("RGB")
    except Exception as exc:
        raise HTTPException(400, f"Failed to download image: {exc}")

    device = _state["device"]

    if _state["backend"] == "open_clip":
        tensor = _state["preprocess"](image).unsqueeze(0).to(device)
        with torch.no_grad():
            emb = _state["model"].encode_image(tensor)
            emb = emb / emb.norm(p=2, dim=-1, keepdim=True)
    else:
        inputs = _state["preprocess"](images=image, return_tensors="pt").to(device)
        with torch.no_grad():
            vision_out = _state["model"].vision_model(pixel_values=inputs["pixel_values"])
            emb = _state["model"].visual_projection(vision_out.pooler_output)
            emb = emb / emb.norm(p=2, dim=-1, keepdim=True)

    vector = emb.squeeze().cpu().tolist()
    return EmbeddingResponse(
        embedding=vector,
        dim=_state["dim"],
        model=MODEL_NAME if _state["backend"] == "open_clip" else FALLBACK_MODEL,
    )


class UrlRequest(BaseModel):
    url: str


@app.post("/embed/url", response_model=EmbeddingResponse)
async def embed_url(body: UrlRequest):
    """Backward-compatible alias: accepts {"url": "..."} instead of {"image_url": "..."}."""
    return await embed_image(ImageRequest(image_url=body.url))


@app.post("/embed/batch-text")
async def embed_batch_text(body: list[TextRequest]):
    """Batch embed multiple texts in one call."""
    if "model" not in _state:
        raise HTTPException(503, "Model not loaded")

    texts = [b.text.strip() for b in body if b.text.strip()]
    if not texts:
        return []

    device = _state["device"]

    if _state["backend"] == "open_clip":
        tokens = _state["tokenizer"](texts).to(device)
        with torch.no_grad():
            embs = _state["model"].encode_text(tokens)
            embs = embs / embs.norm(p=2, dim=-1, keepdim=True)
    else:
        inputs = _state["tokenizer"](
            texts, return_tensors="pt", padding=True, truncation=True, max_length=77
        ).to(device)
        with torch.no_grad():
            text_out = _state["model"].text_model(
                input_ids=inputs["input_ids"],
                attention_mask=inputs["attention_mask"],
            )
            embs = _state["model"].text_projection(text_out.pooler_output)
            embs = embs / embs.norm(p=2, dim=-1, keepdim=True)

    return [
        {"embedding": embs[i].cpu().tolist(), "dim": _state["dim"]}
        for i in range(len(texts))
    ]
