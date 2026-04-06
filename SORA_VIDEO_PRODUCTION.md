# Dresser x Sora — Полный продакшен-гайд

> Каждый ролик разбит на отдельные клипы (shots) по 10-20 сек, каждый клип — готовый Sora-промпт.
> После генерации клипы монтируются в CapCut: добавляются субтитры, звук (ElevenLabs), музыка, переходы.

---

## Общие правила Sora-продакшена

### Визуальный стиль (применять ко ВСЕМ промптам)

Добавляй в конец каждого промпта следующий style suffix, чтобы сохранить единый визуальный язык бренда:

```
Style: cinematic fashion editorial, luxury magazine aesthetic. Color palette:
deep noir blacks, warm porcelain whites, burgundy (#8B1A3A) accents,
champagne gold (#C9A96E) highlights. Shot on anamorphic lens with shallow
depth of field. Color grading: desaturated with rich shadows and warm
midtones, similar to Vogue editorial photography. Vertical 9:16 aspect ratio
for TikTok. High-end fashion commercial quality.
```

### Персонаж ДРЕСС — визуальный reference

Во всех промптах, где появляется ДРЕСС, используй это описание:

```
A sleek, stylized mannequin-like humanoid figure. Smooth matte-black skin
with no facial features except two glowing champagne-gold eyes that convey
emotion through subtle shape changes (narrowing for sarcasm, widening for
surprise). Tall, slim, androgynous proportions like a high-fashion mannequin.
The figure wears different outfits in each scene but always has a subtle
burgundy glow along the edges of its silhouette, like a fashion halo.
Movements are smooth and confident, with elegant hand gestures.
```

### Технические параметры

- **Модель:** `sora-2-pro` (для финальных версий), `sora-2` (для тестов)
- **Разрешение:** 1080p
- **Длительность клипа:** 10-20 сек (оптимально 15 сек)
- **Формат:** вертикальный 9:16
- **Количество клипов на ролик:** 2-5 штук

### Пайплайн производства одного ролика

```
1. Выбрать сценарий из этого документа
2. Сгенерировать каждый SHOT через Sora (промпты ниже — копипаст)
3. Сгенерировать озвучку через ElevenLabs (скрипт ниже)
4. Собрать в CapCut:
   - Склеить shots в нужном порядке
   - Наложить голос
   - Добавить субтитры (крупные, bold, с анимацией)
   - Добавить музыку (тихий dark ambient / lo-fi)
   - Добавить плашку @dresser.ai + логотип
5. Экспорт → публикация
```

---

---

# РОЛИК 1: «Я — ДРЕСС» (Интро, знакомство с персонажем)

**Формат:** Первый ролик аккаунта. Вирусное знакомство.
**Хронометраж:** ~45 сек (3 клипа по 15 сек)
**Настроение:** дерзкое, кинематографичное, fashion-show energy

---

### SHOT 1 — «Цифры» (текст на чёрном фоне с нарастанием)

**Sora-промпт:**

```
A vertical 9:16 cinematic sequence on a pure black background. White text
appears letter by letter, as if being typed by an invisible hand, centered on
screen. First line: "В России 146 000 000 человек." — the text glows faintly,
then fades. After a 2-second pause, second line appears the same way: "87% из
них одеваются не по погоде." — each word appears with a subtle camera push-in.
Another pause. Third line appears larger, bolder, in champagne gold color:
"Я пришёл это исправить." The camera slowly dollies forward toward the text
as if approaching something powerful. Dust particles float in the darkness,
catching faint burgundy light from the edges of frame. The atmosphere is
dramatic and mysterious, like the opening of a luxury fashion film. Minimal,
elegant typography against deep black. Cinematic 24fps, shallow depth of field
on the particle effects. No people, no objects — just text and darkness and
floating particles.
```

**Озвучка (ElevenLabs):** тишина — только текст на экране. Тихий low bass drone на фоне.

---

### SHOT 2 — «Появление ДРЕСС» (персонаж выходит из темноты)

**Sora-промпт:**

```
A vertical 9:16 cinematic shot. A dark, minimalist runway-like space with
polished black reflective floor stretching into the distance. Faint burgundy
spotlights create pools of light on the floor. From the darkness at the far
end, a sleek mannequin-like humanoid figure walks confidently toward camera
in a slow, deliberate runway walk. The figure has smooth matte-black skin,
no facial features except two glowing champagne-gold eyes. It wears a
perfectly tailored black double-breasted overcoat over a black turtleneck.
Burgundy light traces the edges of its silhouette like a glowing fashion
halo. The camera is low angle, slowly dollying backward as the figure
approaches, creating a powerful entrance. The reflective floor mirrors the
figure and the lights. Fog wisps curl at floor level. The lighting is
dramatic — think Alexander McQueen runway meets Blade Runner. Each footstep
produces a subtle ripple in the reflection below. The figure stops at
medium-close framing, tilts its head slightly with confidence, and its
golden eyes narrow as if smirking. Ultra cinematic, 24fps, anamorphic lens
flares from the burgundy spotlights. Fashion editorial quality.
```

**Озвучка (ElevenLabs):**
```
Привет. Я — ДРЕСС. Искусственный интеллект.
Я знаю, какая завтра погода.
Какой у тебя бюджет.
И что в твоём гардеробе сочетается… а что — нет.
```

---

### SHOT 3 — «Обещание» (ДРЕСС смотрит в камеру, финальная фраза)

**Sora-промпт:**

```
A vertical 9:16 close-up cinematic shot of the mannequin-like humanoid figure
called DRESS. Smooth matte-black skin, two glowing champagne-gold eyes that
are the only facial features. The figure is framed from chest up, wearing a
perfectly tailored charcoal suit with a burgundy pocket square. Behind it: a
massive floor-to-ceiling digital screen displaying a fast-moving montage of
fashion imagery — runway shots, street style, outfit combinations — all
slightly blurred and desaturated to keep focus on the figure. The camera
slowly pushes in from medium close-up to extreme close-up on the golden
eyes. Dramatic side lighting: warm champagne light from left, cool blue-black
from right, creating high-contrast editorial portrait. The figure makes a
subtle confident gesture with one hand — a casual dismissive wave. Its eyes
narrow playfully as if winking without eyelids. Dust particles and tiny
sparkles float in the air, catching the light. At the very end of the clip,
a sleek burgundy-and-gold logo reading "DRESSER" materializes in glowing
particles between the figure and camera. Ultra premium aesthetic, like a
Dior or Gucci commercial directed by David Fincher. 24fps, shallow depth
of field, anamorphic bokeh.
```

**Озвучка (ElevenLabs):**
```
Я подберу тебе образ за три секунды. Каждый день.
И да — я одеваюсь лучше тебя.
Но не переживай. Я тут чтобы помочь.
…Ну и немного поиздеваться.
Подписывайся. Будет стильно.
```

---

### Монтаж ролика 1 в CapCut:
- SHOT 1 → SHOT 2 (переход: быстрый smash cut в момент «исправить»)
- SHOT 2 → SHOT 3 (переход: match cut на движение камеры вперёд)
- Субтитры: каждое слово появляется с punch-эффектом, ключевые слова крупнее и в burgundy
- Музыка: dark cinematic trap beat, bass-heavy, нарастает к SHOT 3
- Финал: логотип Dresser + текст «Ссылка в био» с золотым shimmer

---

---

# РОЛИК 2: «Москва. +2. Дождь.» (Ежедневный формат «Погода vs Стиль»)

**Формат:** Утренний ежедневный ролик
**Хронометраж:** ~30 сек (3 клипа по 10 сек)
**Настроение:** контраст комедии и стиля, быстрый монтаж

---

### SHOT 1 — «Хаос на улице» (мем-ситуация: люди под дождём)

**Sora-промпт:**

```
A vertical 9:16 cinematic street-level shot of a rainy Moscow morning.
Grey overcast sky, heavy rain falling in visible streaks. A wide Moscow
sidewalk near a metro station, wet asphalt reflecting neon signs and traffic
lights in puddles. Several people rush past camera, all poorly dressed for
the weather: one person in sneakers and a thin hoodie completely soaked,
another holding a newspaper over their head, a third in flip-flops splashing
through a puddle with a look of regret. The scene is shot handheld with
slight shake for documentary feel. Colors are cold and desaturated — steel
grey, muted blue, concrete tones. Rain droplets hit the camera lens.
A digital weather overlay appears in the top-right corner: "+2°C" and a
rain icon, styled like a sleek minimal weather widget with burgundy accent
line. The overall mood is darkly comedic — urban chaos, everyone
underdressed. Shot at eye level, tracking sideways as people rush past.
Cinematic but with a raw, street-photography energy. 24fps, real rain
physics, visible breath condensation.
```

**Озвучка (ElevenLabs):**
```
Москва. Плюс два. Дождь весь день.
И вот что происходит каждое утро.
```

---

### SHOT 2 — «Модный приговор» (ДРЕСС появляется, осуждает)

**Sora-промпт:**

```
A vertical 9:16 shot. Split-screen composition: Left half shows a still
freeze-frame of a person caught mid-stride in the rain wearing completely
wrong clothes — thin denim jacket, white sneakers soaked through, no
umbrella, hair plastered to forehead, expression of misery. The image
has a red-tinted overlay and a stamped "X" mark in bold red. Right half
is initially black. Then from the right side, the DRESS figure slides
into frame — the sleek matte-black mannequin with golden glowing eyes.
DRESS stands against a clean black background, arms crossed, head tilted
in disapproval. Its golden eyes narrow judgmentally. It slowly raises one
hand and makes a "no-no-no" finger wag gesture. The lighting on DRESS is
premium: side-lit with warm burgundy from the left, cool light from above.
The contrast between the messy rainy chaos on the left and the sleek,
controlled elegance on the right is stark. The split-screen divider is a
thin burgundy line with subtle golden shimmer. Cinematic quality, dramatic
lighting contrast between the two halves. 24fps.
```

**Озвучка (ElevenLabs):**
```
Кроссовки. Джинсовка. В плюс два и дождь.
Это не храбрость. Это стихийное бедствие.
Давай исправлять.
```

---

### SHOT 3 — «Спасение» (правильный образ разворачивается в кадре)

**Sora-промпт:**

```
A vertical 9:16 cinematic fashion-editorial shot. A stunning outfit displayed
on an invisible mannequin form, floating in a dark void-like luxury showroom
space. The outfit: a perfectly draped olive-green waterproof trench coat with
visible texture of waxed cotton, underneath a warm cream chunky-knit
turtleneck sweater, paired with tailored dark navy wool trousers with
a subtle crease, and polished dark brown leather Chelsea boots with visible
rain droplets beading on the waterproof leather. The camera does a slow
orbital move around the outfit, starting from 3/4 angle and sweeping to
front view. Each garment piece is lit individually: the trench coat catches
dramatic side light showing its texture, the sweater has soft warm light
emphasizing its knit pattern, the boots gleam with reflected light.
Small floating text labels appear next to each item in clean minimal
typography: "Тренч — 8 900₽ WB" next to the coat, "Свитер — 3 200₽ Ozon"
next to the sweater, "Брюки — 4 100₽ Lamoda" near trousers, "Челси —
5 800₽ WB" near boots. A subtle rain effect — gentle water droplets — falls
past the outfit but the clothes remain perfectly dry, demonstrating weather
resistance. Background: pure black with faint burgundy spotlight creating
a pool of light below. Total price "22 000₽" appears at the bottom in
champagne gold. Premium commercial quality like a Burberry or COS ad.
Slow motion, 24fps, shallow depth of field with beautiful bokeh on the
background particles.
```

**Озвучка (ElevenLabs):**
```
Тренч — восемь девятьсот, WB. Держит дождь.
Свитер — три двести, Ozon. Кашемир.
Брюки — четыре сто, Lamoda. Шерсть.
Челси — пять восемьсот, WB. Кожа.
Двадцать две тысячи. Сухой. Стильный. Живой.
Dresser собирает такой образ каждое утро. Под твой город. Под твою погоду.
```

---

### Монтаж ролика 2 в CapCut:
- SHOT 1 → SHOT 2: whip-transition (резкий swipe вправо)
- SHOT 2 → SHOT 3: dissolve через burgundy fade
- Субтитры: цены выделены крупно и в золоте, названия магазинов — белым
- Музыка: начало — тревожный ambient с каплями дождя; переход на стильный minimal beat
- Sound effects: звук дождя в SHOT 1, «неправильный зуммер» в SHOT 2, мягкий «шимммер» в SHOT 3
- Финал: плашка «Dresser — образ дня каждое утро» + логотип

---

---

# РОЛИК 3: «AI одевает айтишника на свидание»

**Формат:** Wow-контент из серии «AI одевает...»
**Хронометраж:** ~50 сек (4 клипа)
**Настроение:** комедия → трансформация → вдохновение

---

### SHOT 1 — «Запрос о помощи» (сообщение на экране телефона)

**Sora-промпт:**

```
A vertical 9:16 extreme close-up of a smartphone screen in someone's hand.
The phone displays a messaging app with a dark interface. A new message
bubble appears with typing animation: "ДРЕСС, первое свидание завтра.
Бюджет 7000₽. ПОМОГИ." The text appears word by word with a soft typing
sound implied by the visual rhythm. The hand holding the phone is slightly
trembling — nervous energy. The phone screen is the brightest element in
frame, illuminating the holder's fingers with cool blue-white light.
Background is completely dark and blurred. The camera slowly pushes in on
the message. After the message completes, three animated dots appear below
it (typing indicator), then a response bubble slides up: "Спокойно. ДРЕСС
знает." in burgundy-colored text. The phone screen has subtle reflections.
The aesthetic is moody and intimate, like a scene from the movie "Her."
Cinematic, shallow depth of field focused on the text, 24fps. The phone
model is modern with thin bezels.
```

**Озвучка (ElevenLabs):**
```
Мне написали: «Первое свидание. Бюджет семь тысяч. Спаси.»
Окей. Вызов принят.
```

---

### SHOT 2 — «До» (типичный образ айтишника — комедийный)

**Sora-промпт:**

```
A vertical 9:16 full-body portrait shot of a young man in his mid-20s
standing awkwardly in a cluttered bedroom. He represents the "before" state.
He wears: an oversized faded grey t-shirt with a barely visible tech
conference logo, baggy cargo shorts that reach below his knees despite it
being cold weather, worn-out New Balance sneakers with visible dirt, and
mismatched socks — one black, one dark blue. His posture is slightly
hunched, hands in pockets, looking uncertain. The bedroom behind him has
a dual-monitor setup glowing blue, energy drink cans, a gaming chair.
The lighting is harsh overhead fluorescent — unflattering, washing out
skin tones. The camera is static, straight-on, like a police mugshot
framing. A large red stamp reading "КРИТИЧНО" (CRITICAL) slams onto the
screen with a shake effect, overlaying the image. The overall tone is
comedic and slightly exaggerated but still realistic enough to be
relatable. Muted, unflattering colors — fluorescent green tints, grey
tones. 24fps, sharp focus throughout.
```

**Озвучка (ElevenLabs):**
```
Давай оценим текущую ситуацию.
Футболка с конференции. Карго-шорты. В марте.
И... это... носки разные?
Диагноз: критическое состояние. Приступаем к спасению.
```

---

### SHOT 3 — «Сборка образа» (вещи появляются одна за другой в пространстве)

**Sora-промпт:**

```
A vertical 9:16 cinematic sequence in a dark, luxurious void space with
polished black reflective floor. Four clothing items materialize one by one
from particles of golden light, each floating at eye level and slowly
rotating. First: a fitted black merino wool turtleneck sweater — the camera
zooms into its fine knit texture, showing the quality of the material. It
floats to the left. Second: slim-fit dark charcoal wool trousers with a
clean pressed crease — they unfold elegantly as if being worn by an invisible
body, floating center. Third: clean minimalist white leather sneakers with
subtle off-white sole — they appear with a soft golden sparkle, hovering
below the trousers. Fourth: a structured dark navy cotton bomber jacket
with matte black zipper — it materializes last and floats to complete the
outfit silhouette. All four items now float together forming a complete
outfit shape on an invisible body. The camera does a slow 180-degree arc
around the assembled outfit. Small price tags float next to each item in
clean sans-serif typography: "Водолазка 1 800₽ Ozon", "Брюки 2 500₽ WB",
"Кеды 2 200₽ Lamoda", "Бомбер 1 800₽ WB". Lighting: dramatic directional
spots with burgundy rim light. Particles of gold dust float in the air.
The mood is transformative and premium — like a luxury unboxing crossed
with a magic spell. 24fps, slow motion feel, shallow depth of field.
```

**Озвучка (ElevenLabs):**
```
Чёрная водолазка — тысяча восемьсот, Ozon. Базовая, но идеальная.
Тёмные брюки — две пятьсот, WB. Прямой крой, шерсть.
Белые кеды — две двести, Lamoda. Чистые линии.
И бомбер — тысяча восемьсот, WB. Завершающий штрих.
```

---

### SHOT 4 — «После» (финальный образ + панчлайн)

**Sora-промпт:**

```
A vertical 9:16 cinematic fashion editorial portrait. The same young man
from SHOT 2 is now transformed: he stands confidently in a beautifully
lit setting — a minimalist modern café interior with warm Edison bulb
lighting, exposed concrete walls, and green plants in the soft background
blur. He wears the complete outfit: fitted black turtleneck, dark charcoal
slim trousers, clean white sneakers, and the navy bomber jacket worn
open casually. His posture is now upright and relaxed, one hand adjusting
the jacket collar, slight confident half-smile. The camera slowly dollies
in from full-body to medium shot. The lighting is warm and flattering:
golden hour quality from a window at camera-left, soft fill from the
ambient café lights. Color grading: warm, inviting tones — amber, soft
cream, with the outfit's dark tones providing elegant contrast. A price
total appears at the bottom of frame in champagne gold: "ИТОГО: 8 300₽"
with a line-through showing "7 000₽ бюджет" and a checkmark. The mood
is the complete opposite of SHOT 2: confidence, warmth, readiness.
Like a GQ editorial portrait in a lifestyle setting. At the end, a subtle
split-screen wipe shows the "before" on the left fading away as the
"after" takes the full frame. 24fps, shallow depth of field, beautiful
bokeh from the café lights.
```

**Озвучка (ElevenLabs):**
```
Итого: шесть тысяч триста рублей. На оставшиеся — кофе для двоих.
Если свидание пройдёт хорошо — скажешь спасибо ДРЕСС.
Если плохо… Ну, хотя бы выглядел достойно.
Dresser. Образ за секунды. Ссылка в био.
```

---

### Монтаж ролика 3 в CapCut:
- SHOT 1 → SHOT 2: smash cut с звуком «error buzzer»
- SHOT 2 → SHOT 3: glitch transition (как будто система перезагружается)
- SHOT 3 → SHOT 4: smooth morph / match cut с золотыми частицами
- Субтитры: цены анимированы (выскакивают как price tags), «КРИТИЧНО» — красным с тряской
- Музыка: комичный awkward звук в SHOT 1-2, переход на стильный beat в SHOT 3-4
- Финал: логотип Dresser + «@dresser.ai»

---

---

# РОЛИК 4: «Дорого vs Wildberries»

**Формат:** Серия «Сколько стоит твой образ?»
**Хронометраж:** ~45 сек (4 клипа)
**Настроение:** wow от контраста цен, shopping-energy

---

### SHOT 1 — «Селебрити-лук» (оригинальный дорогой образ)

**Sora-промпт:**

```
A vertical 9:16 shot styled like a paparazzi fashion photograph. A
glamorous woman in her late 20s walks out of an upscale Moscow restaurant
(think Patriarch's Ponds area). She wears a head-to-toe luxury outfit: a
camel-colored oversized cashmere coat (Bottega Veneta style), a cream silk
blouse visible at the neckline, wide-leg tailored cream trousers, pointed
beige leather heels, and a structured dark brown leather handbag. The
camera captures her mid-stride from across the street, slight telephoto
compression like real paparazzi. Evening golden hour light. The sidewalk
is clean Moscow European-quarter style with architectural details. Small
bokeh lights from restaurant windows behind her. The image quality is
sharp but has the slight candid energy of a street-style photo. A large
price tag graphic slams into frame: "₽ 847 000" in bold white text on
a dark overlay at the bottom. The number has a subtle shake animation
on appearance. Warm tones, desaturated slightly for editorial feel.
24fps, handheld micro-movements for authentic feel.
```

**Озвучка (ElevenLabs):**
```
Этот образ стоит восемьсот сорок семь тысяч рублей.
Пальто — Bottega, двести восемьдесят тысяч.
Блуза — Loro Piana, девяносто тысяч.
Сумка — двести тысяч.
Красиво? Безусловно. Но ДРЕСС может лучше.
```

---

### SHOT 2 — «ДРЕСС разбирает образ» (элементы разлетаются)

**Sora-промпт:**

```
A vertical 9:16 stylized graphic sequence. The luxury outfit from SHOT 1
is displayed as a flat-lay arrangement on a dark charcoal surface, shot
from directly above (bird's-eye view). The camera slowly zooms in. Each
piece of clothing is neatly laid out: coat at top, blouse below it,
trousers folded to the side, heels at bottom, bag to the right. Thin
glowing burgundy lines connect each item to a floating label showing the
category: "ВЕРХ", "НИЗ", "ОБУВЬ", "АКСЕССУАР". The DRESS figure's hand
(smooth matte-black, elegant fingers with burgundy-glowing nail tips)
enters frame from the bottom and makes a swiping gesture across the
arrangement. As the hand swipes, each luxury item dissolves into golden
particles that swirl upward and out of frame. One by one, left to right,
each garment disintegrates beautifully. After all items are gone, the
dark surface is empty for a beat. Then the hand makes a snapping gesture.
The lighting is dramatic overhead with burgundy edge lights. The particle
effects are dense and sparkly. 24fps, smooth camera, premium feel.
```

**Озвучка (ElevenLabs):**
```
Пальто. Блуза. Брюки. Обувь. Сумка.
Пять элементов. Запомнили силуэт?
Теперь смотрите, что я нашёл.
```

---

### SHOT 3 — «Аналоги с маркетплейсов» (вещи собираются из частиц)

**Sora-промпт:**

```
A vertical 9:16 cinematic sequence continuing from SHOT 2. Same bird's-eye
dark surface, now empty. Golden particles that flew away now swirl back down
from the top of frame, this time reforming into NEW, more affordable
clothing items that assemble piece by piece. First: a structured camel wool
coat (not cashmere, but visually similar silhouette) materializes from
particles, landing flat. A floating price tag appears: "11 900₽ — WB".
Second: a cream satin blouse forms next to it: "2 800₽ — Ozon". Third:
wide-leg cream trousers: "3 400₽ — Lamoda". Fourth: pointed beige pumps:
"4 200₽ — WB". Fifth: a structured brown bag: "5 700₽ — Ozon". Each
item materializes with a satisfying golden shimmer and lands in the same
flat-lay positions as the originals from SHOT 2, creating a visual mirror.
The camera slowly pulls out to reveal the complete arrangement. Marketplace
logos (small, subtle: WB purple, Ozon blue, Lamoda black) appear next to
relevant items. A running total counter appears at the bottom, ticking up
with each item: 11900... 14700... 18100... 22300... 28000. Final total
pulses in champagne gold: "28 000₽". The particle effects are beautiful
and premium. Lighting: same overhead dramatic setup with burgundy accents.
24fps, slow and satisfying assembly feel.
```

**Озвучка (ElevenLabs):**
```
Пальто — похожий крой, шерсть — одиннадцать девятьсот, WB.
Блуза — атлас, такой же цвет — две восемьсот, Ozon.
Брюки — тот же силуэт — три четыреста, Lamoda.
Туфли — четыре двести, WB.
Сумка — пять семьсот, Ozon.
Итого: двадцать восемь тысяч.
```

---

### SHOT 4 — «Сравнение» (два образа рядом + панчлайн)

**Sora-промпт:**

```
A vertical 9:16 cinematic split-screen comparison shot. Left side: the
original luxury outfit on a figure in a warm-lit luxury setting, with a
dark overlay and text "847 000₽" in small white type at the bottom.
Right side: the affordable alternative outfit on a similar figure in an
equally stylish setting, with text "28 000₽" in champagne gold. Both
figures stand in similar poses — confident, elegant. The outfits look
remarkably similar in silhouette and color story. The split is divided
by a thin animated burgundy line. The camera slowly pushes in on both
sides simultaneously. After 5 seconds, the right side expands to take
over the full screen with a smooth wipe transition, and the figure on
the right does a slight confident turn showing the outfit. Text appears
at bottom: "В 30 раз дешевле. Тот же стиль." in clean typography.
Then the DRESS figure fades in as a ghostly overlay in the corner,
arms crossed, golden eyes glowing with satisfaction. The lighting is
warm and editorial on both sides. Color grading: the left side is
slightly cooler/more desaturated, the right side slightly warmer and
more inviting — subtle bias toward the affordable version. 24fps,
premium commercial quality.
```

**Озвучка (ElevenLabs):**
```
Восемьсот сорок семь тысяч. Или двадцать восемь.
Тот же силуэт. Та же палитра. В тридцать раз дешевле.
На оставшиеся — отпуск. Или тридцать таких образов.
Dresser находит аналоги за секунды. Три маркетплейса. Один клик.
```

---

### Монтаж ролика 4 в CapCut:
- SHOT 1 → SHOT 2: zoom-in transition на пальто, переходящий в flat lay
- SHOT 2 → SHOT 3: бесшовный — частицы улетают и прилетают
- SHOT 3 → SHOT 4: smooth wipe up
- Субтитры: цены очень крупные, оригинальные — красным, аналоги — золотым
- Музыка: luxury fashion show beat, minimal и стильный
- Sound effects: «ча-чинг» при появлении каждой цены аналога, shimmer на финальную сумму

---

---

# РОЛИК 5: «Модная полиция — весенние преступления»

**Формат:** Серия «Модная полиция»
**Хронометраж:** ~30 сек (3 клипа по 10 сек)
**Настроение:** комедийно-дерзкое, быстрый монтаж

---

### SHOT 1 — «Сирена» (красная тревога, хук)

**Sora-промпт:**

```
A vertical 9:16 dramatic opening shot. Pure black background. Two burgundy
police-style warning lights spin into frame from opposite sides, casting
rotating red-burgundy light beams across the darkness. Between the lights,
bold text materializes letter by letter in distressed law-enforcement
stencil font: "МОДНАЯ ПОЛИЦИЯ" (FASHION POLICE). The text glows with
a pulsing burgundy light. Below it, smaller text: "ВЕСЕННИЕ ПРЕСТУПЛЕНИЯ"
(SPRING CRIMES). The camera shakes subtly as if hit by an impact. Then
the DRESS figure drops into frame from above, landing in a superhero
three-point landing pose on the reflective black floor, creating a
ripple in the reflection. DRESS rises slowly to standing, adjusting the
lapels of a sleek black trench coat. Its golden eyes scan left to right
as if surveying a crime scene. Fog rolls across the floor. The rotating
burgundy lights continue in the background. The mood is dramatized parody
of a crime show opening — serious but clearly tongue-in-cheek. Dark,
moody, cinematic. 24fps, slow-motion on the landing, normal speed on
the rise.
```

**Озвучка (ElevenLabs):**
```
Внимание. Модная полиция. Весенние преступления.
Сегодня — три нарушения, за которые должен быть срок.
```

---

### SHOT 2 — «Преступление номер один» (пример антилука)

**Sora-промпт:**

```
A vertical 9:16 street photography style shot capturing a fashion crime.
A person walking on a Moscow spring street, temperature around +8°C
(visible from light jackets on background pedestrians). The subject wears:
a heavy winter puffer jacket (way too warm for the weather), paired with
shorts and sandals with socks underneath. The outfit combination is
absurdly mismatched — winter on top, summer on bottom. The camera captures
this from across the street, medium shot. The image is initially normal,
then a dramatic "evidence photo" treatment is applied: the color shifts
to high-contrast black and white, a red circle highlights the sandals-
with-socks area, a red circle highlights the puffer jacket, and red
arrows point between them with a question mark. Text stamps appear:
"Улика №1" (Evidence #1). The edges of the frame get a red vignette.
The treatment makes it look like forensic crime scene photography applied
to fashion. Overcast spring daylight, bare trees with first buds visible,
puddles on the sidewalk. 24fps, starts in color then shifts to the
evidence treatment.
```

**Озвучка (ElevenLabs):**
```
Преступление первое. Пуховик плюс шорты плюс сандалии с носками.
Плюс восемь на улице. Человек не смог выбрать сезон — и взял все сразу.
Это не layering. Это крик о помощи.
```

---

### SHOT 3 — «Приговор и исправление» (правильная альтернатива)

**Sora-промпт:**

```
A vertical 9:16 cinematic transformation shot. Left side of frame: the
crime scene photo from SHOT 2 in its evidence treatment (black and white,
red circles), displayed as if pinned to a dark evidence board with
actual pins and string connecting the fashion crimes. Right side: a clean,
bright space where a perfect spring outfit materializes piece by piece.
A light cotton-blend jacket in sage green, a clean white t-shirt, dark
straight jeans, and white leather minimalist sneakers. Each piece appears
with a satisfying golden particle effect. The outfit is displayed on an
invisible form, floating. The camera slowly tracks from the crime board
on the left to the solution on the right, as if moving from diagnosis
to cure. The left side has cold, harsh lighting; the right side has warm,
flattering editorial light. The DRESS figure's hand enters from the right
edge, making a chef's-kiss gesture. A floating verdict stamp in burgundy
descends onto the crime photo: "ВИНОВЕН" (GUILTY). Then on the new
outfit: "СПАСЁН" (SAVED) in champagne gold. Price tags float next to
each new item. Total at bottom: "9 800₽". The contrast between ugly
crime board and beautiful solution is the emotional payoff. 24fps.
```

**Озвучка (ElevenLabs):**
```
Приговор: виновен.
Исправление: лёгкая куртка, белая футболка, прямые джинсы, кеды.
Девять тысяч восемьсот. Три маркетплейса.
И никаких сандалий с носками. Пожалуйста.
Dresser. Преступления не допустим.
```

---

---

# РОЛИК 6: «Правило дня — Правило третей»

**Формат:** Микро-урок стиля (серия «Правило дня»)
**Хронометраж:** ~15 сек (2 клипа)
**Настроение:** быстрое, полезное, визуально чёткое

---

### SHOT 1 — «Неправильно» (образ без правила)

**Sora-промпт:**

```
A vertical 9:16 clean studio shot. A figure stands center-frame against
a gradient background transitioning from charcoal grey at top to slightly
lighter grey at bottom. The figure wears a monochrome all-black outfit
where every piece is the same shade: black crewneck, black trousers,
black shoes — no contrast, no visual interest, completely flat. The
lighting is even and unflattering — flat frontal light that eliminates
all shadow and dimension. The figure looks dull and undefined. A large
semi-transparent "X" in muted red overlays the figure. Thin horizontal
lines appear at three points dividing the figure into thirds (like the
rule-of-thirds grid), and all three sections are labeled identically:
"ЧЁРНЫЙ" (BLACK). The mood is deliberately boring and flat — this is
the "wrong" example. Clean, minimal, infographic style mixed with
fashion photography. Static camera, center-framed, no movement except
the overlays appearing. 24fps, high clarity.
```

**Озвучка (ElevenLabs):**
```
Правило дня. Правило третей.
Когда все три зоны одинаковые — образ мёртв.
```

---

### SHOT 2 — «Правильно» (образ с правилом третей)

**Sora-промпт:**

```
A vertical 9:16 clean studio shot, same setup as SHOT 1 but transformed.
Same gradient background, but now slightly warmer — dark charcoal with a
hint of burgundy. The same figure now wears an outfit using the rule of
thirds: top third (head/neck area) — a burgundy scarf or neckpiece
creating a color accent; middle third (torso) — a cream chunky-knit
sweater providing light contrast; bottom third (legs/feet) — dark navy
tailored trousers and tan suede Chelsea boots. The three horizontal
dividing lines return, but now each section is labeled with its role:
"АКЦЕНТ" (ACCENT) at top, "СВЕТ" (LIGHT) in middle, "БАЗА" (BASE) at
bottom. Each section has a different color swatch circle next to its label:
burgundy, cream, navy. The lighting is now dramatic and flattering:
three-point setup with warm key light creating beautiful shadows that
add dimension. A large champagne-gold checkmark overlays the figure.
The camera does a very slow push-in. The mood is elegant, educational,
aspirational. The difference from SHOT 1 is stark and immediate.
24fps, shallow depth of field softening the background.
```

**Озвучка (ElevenLabs):**
```
Верх — акцент. Середина — свет. Низ — база.
Три зоны, три задачи, три оттенка.
Образ живой. Запомни.
```

---

---

# РОЛИК 7: «Новый iPhone стоит 130 000» (Реактивный контент)

**Формат:** Серия «BREAKING ДРЕСС» — реакция на инфоповод
**Хронометраж:** ~30 сек (3 клипа по 10 сек)
**Настроение:** ироничное, провокационное, быстрое

---

### SHOT 1 — «Заявление» (цена iPhone на экране)

**Sora-промпт:**

```
A vertical 9:16 dramatic product-reveal style shot. A gleaming new
smartphone (generic premium design — thin bezels, titanium frame, triple
camera) slowly rotates on a glossy black pedestal in a dark Apple-store-
like void. Dramatic single-source overhead white spotlight creates a
perfect pool of light on the phone. The phone catches light on its edges,
creating lens flares. It rotates 180 degrees over the duration of the
shot. After the phone completes its rotation, a massive price tag drops
into frame from above with a heavy thud effect: "130 000 ₽" in bold
red-on-white typography, the number is enormous, taking up a third of
the screen. The price tag swings slightly on impact like a physical
cardboard tag. The camera pulls back slightly as if recoiling from the
price. The mood starts as a typical premium tech reveal, then subverts
it with the jarring price display. Clean, minimalist, Apple-commercial
aesthetics. 24fps, slow smooth rotation, dramatic lighting.
```

**Озвучка (ElevenLabs):**
```
Новый iPhone. Сто тридцать тысяч рублей.
Красивый? Безусловно. Но знаете, что я могу собрать за эти деньги?
```

---

### SHOT 2 — «Альтернатива» (вихрь образов)

**Sora-промпт:**

```
A vertical 9:16 kinetic montage shot. Starting from the same dark void,
the smartphone from SHOT 1 dissolves into a burst of golden particles
that scatter across the frame. From these particles, clothing items begin
materializing rapidly in a swirling vortex around the center of frame —
a visual tornado of fashion. Coats, sweaters, jeans, boots, sneakers,
bags, scarves, sunglasses — dozens of items spinning in a controlled
spiral, each rendered in photorealistic detail. They spin faster and
faster. Floating counters appear tracking the growing collection:
"12 вещей..." "24 вещи..." "36 вещей..." "42 вещи!" — numbers ticking
up in champagne gold. Then the vortex slows and the items arrange
themselves into organized rows, creating a top-down flat-lay grid of
a complete seasonal wardrobe. The camera transitions from eye-level
(watching the vortex) to overhead (looking down at the organized grid).
Each row represents an outfit combination, color-coordinated. A final
count appears: "42 вещи. 15 образов. 3 маркетплейса." Background:
deep black with burgundy particle trails from the vortex. Premium,
energetic, satisfying to watch. 24fps, dynamic camera movement.
```

**Озвучка (ElevenLabs):**
```
Полный гардероб на сезон.
Сорок две вещи. Пятнадцать готовых образов.
Wildberries. Ozon. Lamoda.
И ещё останется на чехол. Для старого телефона.
```

---

### SHOT 3 — «Панчлайн» (ДРЕСС подводит итог)

**Sora-промпт:**

```
A vertical 9:16 medium shot of the DRESS figure — matte-black mannequin
with glowing champagne-gold eyes — standing in the organized wardrobe
grid from SHOT 2, which is now displayed as a massive glowing wall
behind it, like a digital evidence board of fashion possibilities.
DRESS stands facing camera, arms crossed, head tilted with confident
attitude. Its golden eyes are narrowed in playful judgment. The camera
is at eye level, slowly pushing in. DRESS uncrosses its arms and makes
a weighing gesture — one hand held up (the clothes wall behind it glows
brighter), the other hand held low (a ghostly transparent phone appears
there, small and insignificant). The gesture clearly says "priorities."
Then DRESS points directly at camera with one elegant finger. The
background wardrobe wall pulses with burgundy light. At the bottom of
frame, the Dresser logo materializes in champagne gold with the tagline:
"Dresser — бесплатно. iPhone — нет." Dramatic editorial lighting,
shallow depth of field. 24fps.
```

**Озвучка (ElevenLabs):**
```
Приоритеты, друзья. Приоритеты.
Dresser — бесплатно. iPhone — нет.
Выбор за вами. Но я бы выбрал стиль.
```

---

---

# РОЛИК 8: «ДРЕСС одевает города — Питер»

**Формат:** Серия «ДРЕСС одевает города»
**Хронометраж:** ~40 сек (3 клипа)
**Настроение:** атмосферное, поэтичное, с вкраплениями юмора

---

### SHOT 1 — «Атмосфера города» (Питер, дождь, архитектура)

**Sora-промпт:**

```
A vertical 9:16 atmospheric establishing shot of Saint Petersburg, Russia.
A view down a grand Nevsky Prospekt-style avenue in light spring rain.
The classic imperial architecture lines both sides — ornate facades in
muted yellows and pastels, slightly weathered. The sky is a dramatic
silver-grey, rain falls in fine mist. Pedestrians with umbrellas move
along the wide sidewalks. The Neva river is glimpsed at the far end of
the avenue between buildings. Puddles on the granite pavement reflect
the buildings and the sky like mirrors. The camera glides forward at
walking pace, a slow steady dolly shot at eye level, as if the viewer
is walking down the avenue. Cobblestone textures are visible where
puddles don't cover them. A digital weather widget appears in the
upper-right: "Санкт-Петербург" with a location pin, "+6°C", rain and
wind icons, "Ветер 7 м/с". The color palette is distinctly Petersburg:
silvery greys, muted pastels, wet stone. Everything glistens. A lone
tramway passes in the background. The mood is romantic but practically
challenging — beautiful city, terrible weather for clothing choices.
Cinematic, atmospheric, 24fps, slight desaturation.
```

**Озвучка (ElevenLabs):**
```
Питер. Плюс шесть. Дождь. Ветер. Классика.
Город, где зонт — это аксессуар, а не выбор.
Собираю образ для тех, кто живёт на Невском и страдает красиво.
```

---

### SHOT 2 — «Петербургский образ» (стильный лук на фоне архитектуры)

**Sora-промпт:**

```
A vertical 9:16 fashion editorial shot set against iconic Petersburg
architecture. A figure stands on a canal embankment, with a wrought-iron
bridge and a classic yellow imperial building in the soft-focus background.
Light rain continues. The figure wears a perfectly curated Petersburg-
appropriate outfit: a long structured charcoal wool coat reaching below
the knee (windproof, elegant), a cream cable-knit fisherman sweater
visible at the neck, slim dark indigo jeans, and waterproof leather
ankle boots in dark brown. A quality compact umbrella in deep burgundy
is held casually at their side. The wind slightly moves the coat's hem.
The camera captures from 3/4 angle, slowly orbiting to profile view.
The lighting is natural overcast — soft, even, flattering, with the
subtle silver quality unique to Petersburg light. Rain drops bead on
the coat's surface, showing its water-resistant quality. Price tags
appear floating next to each item in the DRESS style: "Пальто 14 500₽
WB", "Свитер 4 200₽ Ozon", "Джинсы 3 800₽ Lamoda", "Ботинки 7 900₽
WB", "Зонт 2 100₽ Ozon". The embankment's wet granite reflects the
figure. The aesthetic is Nordic-editorial: Acne Studios meets
Scandinavian functionality. 24fps, slow elegant camera movement.
```

**Озвучка (ElevenLabs):**
```
Пальто — длина ниже колена, шерсть, ветрозащита. Четырнадцать пятьсот, WB.
Рыбацкий свитер — если Бродский носил, значит проверено. Четыре двести, Ozon.
Индиго-джинсы — три восемьсот, Lamoda.
Ботинки — кожа, водозащита. Семь девятьсот, WB.
И зонт. Потому что это Питер. Две сто, Ozon.
```

---

### SHOT 3 — «ДРЕСС и Питер» (персонаж на набережной)

**Sora-промпт:**

```
A vertical 9:16 cinematic wide shot of the DRESS figure — matte-black
mannequin with golden glowing eyes — standing at the edge of a Petersburg
canal embankment, looking out over the grey water. DRESS wears a long
burgundy overcoat that flows slightly in the wind. It holds an umbrella
but keeps it closed at its side, as if rain doesn't affect it. The
iconic Kazan Cathedral dome is visible in the misty distance. The
rain creates circles on the canal surface. The entire scene is reflected
in the dark water below. The camera is positioned slightly below and
to the side, looking up at DRESS, making it appear powerful against
the dramatic Petersburg skyline. DRESS turns its head toward camera,
golden eyes catching the faint light, and makes a subtle beckoning
gesture — "come, follow me." The mood is atmospheric and poetic: a
mysterious AI figure against one of the world's most beautiful cities.
Muted color palette: silver, slate, charcoal, with only the burgundy
coat and golden eyes providing color. Fog drifts between the buildings.
Cinematic, painterly quality, like a frame from a Tarkovsky film crossed
with a luxury campaign. 24fps, very slow dolly toward DRESS.
```

**Озвучка (ElevenLabs):**
```
Итого: тридцать две с половиной тысячи. Полный питерский комплект.
Город непростой. Но одеть тебя в нём — это задача для ДРЕСС.
Какой город следующий? Пишите в комменты.
```

---

---

# РОЛИК 9: «История одного образа — Собеседование»

**Формат:** Серия «История одного образа» (сторителлинг)
**Хронометраж:** ~45 сек (4 клипа)
**Настроение:** эмоциональное, вдохновляющее, с тёплым финалом

---

### SHOT 1 — «Сообщение» (запрос помощи)

**Sora-промпт:**

```
A vertical 9:16 intimate close-up shot. A pair of hands typing on a
smartphone, seen from above. The phone screen shows a chat interface
with the message being composed: "Собеседование завтра утром. Бюджет
5000₽. Не знаю что надеть. Помоги 🙏". The hands belong to a young
woman — slightly trembling with nervousness, natural short nails,
a simple thin ring on one finger. The phone screen illuminates her
hands and the wooden desk surface below in cool white light. Around
the phone on the desk: a printed resume with highlighted sections, a
half-empty coffee cup, and a crumpled tissue — signs of stress. The
camera is directly overhead, slowly rotating clockwise while maintaining
focus on the phone. The background desk area is out of focus. The mood
is vulnerable and relatable — everyone has been here. Warm desk lamp
light from the edge of frame creates a cozy but anxious atmosphere.
Night scene — it's late, she's preparing. 24fps, gentle rotation,
shallow depth of field.
```

**Озвучка (ElevenLabs):**
```
Вчера ночью мне написали.
«Собеседование завтра утром. Бюджет пять тысяч. Помоги.»
Эмоджи "сложенные руки". Тревога. Дедлайн.
Знакомо? У ДРЕСС на это три минуты.
```

---

### SHOT 2 — «Сборка под контекст» (ДРЕСС анализирует задачу)

**Sora-промпт:**

```
A vertical 9:16 futuristic data-visualization shot. The DRESS figure
stands in a dark void, facing a massive holographic interface that
floats before it in mid-air. The hologram displays multiple data panels
simultaneously: a weather widget showing "Москва, +12°C, облачно"
on the left; a body-type silhouette diagram in the center; a budget
meter showing "5 000₽" with a circular progress indicator; a style-
context panel reading "СОБЕСЕДОВАНИЕ / ОФИС / СЕРЬЁЗНО" on the right.
DRESS reaches toward the hologram with elegant gestures, swiping
between panels, pinching to zoom on details, dragging style options
around. Its golden eyes glow brighter as it processes. Streams of
golden data particles flow between the panels and DRESS's hands,
like information being absorbed. The holographic displays cast
colorful light reflections on DRESS's matte-black surface — blues
from weather, golds from budget, whites from text. The camera slowly
orbits DRESS from the side to slightly behind, showing both the
figure and the hologram interface. The aesthetic is like Minority
Report meets fashion tech — advanced, sleek, purposeful. Dark
background with the hologram providing all illumination. 24fps,
smooth orbital camera.
```

**Озвучка (ElevenLabs):**
```
Город — Москва, завтра плюс двенадцать, облачно.
Повод — собеседование. Значит серьёзно, но не душно.
Бюджет — пять тысяч. Тесно. Но достаточно.
Три маркетплейса. Поехали.
```

---

### SHOT 3 — «Готовый образ» (результат)

**Sora-промпт:**

```
A vertical 9:16 fashion editorial shot. A young woman in her early-to-mid
20s walks through a modern, light-filled office lobby. She wears the
outfit DRESS assembled: a fitted navy blazer with clean shoulders (not
oversized, professional), a white cotton crew-neck t-shirt underneath
(modern, not stuffy), tailored dark grey ankle-length trousers, and
clean white leather flat shoes. Minimal jewelry: small silver earrings.
Hair is neatly styled but natural. She walks with purpose and growing
confidence — her expression shifts from slight nervousness to a calm,
determined half-smile. The office lobby has floor-to-ceiling windows,
letting in soft overcast daylight. Indoor plants in the background.
The camera tracks backward in front of her (Steadicam reverse tracking
shot) at her walking pace, keeping her in center frame, medium shot.
Her blazer moves naturally with her stride. The lighting is beautiful —
soft window light wrapping around her face and clothes, making
everything look polished but not artificial. Price tags appear floating
beside each garment one at a time: "Блейзер 2 400₽ WB", "Футболка
800₽ Ozon", "Брюки 1 900₽ Lamoda", "Обувь 1 600₽ WB". Total at
bottom: "6 700₽" with the 5000₽ budget shown as exceeded but a note:
"на 1700₽ больше. Зато возьмут на работу." The mood is aspirational
and warm. 24fps, smooth tracking, shallow DOF on the background.
```

**Озвучка (ElevenLabs):**
```
Блейзер — две четыреста, WB. Силуэт, но не костюм.
Белая футболка — восемьсот, Ozon. Современная классика.
Брюки — тысяча девятьсот, Lamoda. Длина — щиколотка.
Обувь — тысяча шестьсот, WB. Чисто и аккуратно.
Да, немного за бюджет. Но это инвестиция, не трата.
```

---

### SHOT 4 — «Развязка» (сообщение "меня взяли")

**Sora-промпт:**

```
A vertical 9:16 emotional payoff shot. Return to the intimate overhead
phone perspective from SHOT 1. But now it's daytime — warm sunlight
streams across the same wooden desk. The phone screen shows a new
message in the chat: "ДРЕСС 🖤 МЕНЯ ВЗЯЛИ!!! Спасибо 🥹🥹🥹" with
multiple celebration emojis. The same hands hold the phone but now
they're steady, relaxed, even slightly raised in a small victory
gesture. On the desk around the phone: a fresh cup of coffee (full,
morning light catching the steam), a company welcome badge/lanyard
partially visible, and the same resume but now with a handwritten
note "Принята!" (Accepted) clipped to it. The camera is overhead,
slowly pulling up and widening the frame to reveal more of the
sunlit desk. The warm golden morning light creates long, hopeful
shadows. A soft golden glow builds at the edges of frame. Then the
shot transitions: the phone screen expands to fill the entire frame,
and from the message, the DRESS figure's golden eyes appear as a
gentle overlay, narrowed warmly — not smug this time, but genuinely
pleased. Below, the Dresser logo fades in with text: "Один образ.
Одна возможность." in champagne gold. The mood is warm, resolved,
genuinely touching. 24fps, slow pullout, soft warm grade.
```

**Озвучка (ElevenLabs):**
```
Через неделю пришло сообщение: «Меня взяли.»
Совпадение?
...ДРЕСС так не думает.
Один образ. Одна возможность. Dresser.
```

---

---

# РОЛИК 10: «ДРЕСС Awards — худшее за неделю»

**Формат:** Еженедельная рубрика «ДРЕСС Awards»
**Хронометраж:** ~40 сек (4 клипа по 10 сек)
**Настроение:** церемония награждения, ироничная пародия

---

### SHOT 1 — «Заставка церемонии»

**Sora-промпт:**

```
A vertical 9:16 parody of an awards ceremony opening. A dark grand stage
with rich burgundy velvet curtains framing the sides. A spotlight beams
down onto center stage where a gleaming golden trophy stands on a black
pedestal — but the trophy is shaped like a clothes hanger (not a person
or Oscar figure, but a literal luxury gold hanger). Above the stage, a
neon sign in elegant script reads "ДРЕСС AWARDS" in champagne gold,
with smaller text below: "Худшее за неделю" (Worst of the Week). The
camera starts wide, showing the full stage, then slowly dollies forward
toward the trophy. Golden confetti falls from above, but it's shaped
like tiny clothing items — miniature shirts, pants, shoes fluttering
down. The stage floor is polished black, reflecting the sign and lights.
Faint audience silhouettes are visible in the extreme foreground —
out-of-focus shapes suggesting a full auditorium. Fog machines create
atmosphere at stage level. The mood is grand and ridiculous at the
same time — full awards ceremony production value for roasting bad
outfits. 24fps, slow push-in, dramatic theatrical lighting.
```

**Озвучка (ElevenLabs):**
```
Еженедельная церемония ДРЕСС Awards.
Номинация: «Модное преступление недели».
Пять претендентов. Один победитель. Ноль оправданий.
```

---

### SHOT 2 — «Номинант» (пример плохого образа)

**Sora-промпт:**

```
A vertical 9:16 shot styled like a movie-premiere red carpet moment,
but satirical. A mannequin (not DRESS, a basic white department-store
mannequin) stands on a red carpet. The mannequin wears an intentionally
terrible outfit combination: a neon green graphic hoodie with oversized
text, formal black pinstriped trousers hiked up too high, brown leather
sandals with thick white sports socks, and a fanny pack worn diagonally
across the chest. Paparazzi flash effects pop from both sides — white
bursts of light simulating camera flashes. The red carpet stretches
behind the mannequin. A backdrop wall behind reads "ДРЕСС AWARDS" with
logos. Below the mannequin, a digital nameplate appears: "НОМИНАНТ №3:
«Не мог определиться с десятилетием»" (Couldn't decide on a decade).
The camera is straight-on at chest height, capturing the full outfit
with red-carpet framing. The flash effects create a stroboscopic feel.
The mood is high-production parody — the same energy as actual red
carpet coverage but the subject is absurd. 24fps, static camera with
dynamic flash effects.
```

**Озвучка (ElevenLabs):**
```
Номинант номер три: «Не мог определиться с десятилетием».
Худи из двадцать двадцатого. Брюки из девяностых. Сандалии из… я не знаю откуда.
Поясная сумка — единственное, что на месте. Но на неправильном месте.
```

---

### SHOT 3 — «Как исправить» (быстрая трансформация)

**Sora-промпт:**

```
A vertical 9:16 dramatic transformation shot. The badly dressed mannequin
from SHOT 2 stands center frame on the red carpet. The DRESS figure
walks into frame from the left side, moving with purpose. DRESS stops
next to the mannequin, looks at the camera with a "watch this" expression
(golden eyes widening), then reaches toward the mannequin with one hand
and makes a snapping gesture. On the snap, the terrible outfit explodes
into golden particles — each garment disintegrating in sequence from top
to bottom in a rapid cascade. The particles swirl around the mannequin in
a fast vortex for 2 seconds, then condense and reform into a completely
new outfit: a clean black oversized blazer, white relaxed t-shirt, straight
dark denim jeans, and clean white sneakers. Simple, modern, effortless.
The transformation is fast — explosion to reformation in about 4 seconds.
The flash effects from SHOT 2 continue during the transformation but
shift from white to warm gold. After the new outfit appears, DRESS steps
back, crosses its arms, and nods approvingly. A verdict stamp descends:
"СПАСЁН" in champagne gold. The red carpet and backdrop remain throughout
for visual continuity. 24fps, the snap-transformation is the key
dramatic moment.
```

**Озвучка (ElevenLabs):**
```
Исправляем.
Блейзер. Белая футболка. Прямые джинсы. Кеды.
Просто? Да. Стильно? Да.
Вот и весь секрет. Не смешивать десятилетия.
```

---

### SHOT 4 — «Победитель недели» (ДРЕСС вручает награду)

**Sora-промпт:**

```
A vertical 9:16 dramatic awards ceremony finale. The stage from SHOT 1,
but now DRESS stands at the podium (a sleek black lectern with a
burgundy Dresser logo). DRESS holds the golden hanger trophy in both
hands, presenting it toward the camera. Spotlight directly overhead,
creating dramatic top-lighting on the trophy which gleams and sparkles.
DRESS's golden eyes are bright with amused satisfaction. Behind DRESS,
a large screen displays this week's "winner" — the worst outfit of the
week shown in a gilded frame with "ПОБЕДИТЕЛЬ" (WINNER) banner. Golden
confetti (clothing-shaped) falls in slow motion. The camera slowly
pushes in on DRESS and the trophy. Then DRESS sets the trophy down and
looks directly at camera, pointing at the viewer with a challenging
gesture. Text appears at the bottom: "Не хочешь сюда попасть? Скачай
Dresser." in clean typography with the Dresser logo. The final frame
has DRESS raising one hand in a royal wave. The mood is the perfect
blend of grandiose and absurd — full ceremony energy for a fashion
roast. 24fps, dramatic lighting, slow confetti.
```

**Озвучка (ElevenLabs):**
```
И победитель этой недели…
Не важно кто. Важно — чтобы это был не ты.
ДРЕСС Awards. Каждое воскресенье.
Не хочешь номинацию? Dresser. Ссылка в био.
```

---

---

# РОЛИК 11: «Собери образ по знаку зодиака — Скорпион»

**Формат:** Серия «Зодиак x Стиль» (вирусная + персонализация)
**Хронометраж:** ~20 сек (2 клипа)
**Настроение:** мистическое, стильное, таргетированное

---

### SHOT 1 — «Символ и атмосфера» (визуальное вхождение в знак)

**Sora-промпт:**

```
A vertical 9:16 mystical, atmospheric opening. Pure black void. A
constellation map slowly fades in — the Scorpio constellation rendered
in thin champagne-gold lines connecting stars that glow like diamonds.
The constellation is centered in frame. Below it, the zodiac symbol
for Scorpio materializes in a slow golden calligraphy stroke, as if
being drawn by an invisible hand. The symbol has a metallic liquid
quality — like molten gold. Around the symbol, subtle dark burgundy
smoke wisps curl and drift. The camera slowly pushes in toward the
constellation. Text appears below the symbol in elegant serif font:
"СКОРПИОН" (SCORPIO). Small secondary text: "23 октября — 21 ноября."
The mood is dark, magnetic, and mystical — matching Scorpio's energy.
Think: astrology app meets luxury fashion editorial. The stars in the
constellation pulse softly, one by one. The entire color palette is
restricted to: black, gold, and deep burgundy. 24fps, very slow
camera movement, ethereal and hypnotic.
```

**Озвучка (ElevenLabs):**
```
Скорпион.
Магнетизм. Контроль. Тёмная элегантность.
Вот что ты наденешь.
```

---

### SHOT 2 — «Образ Скорпиона» (outfit в характере знака)

**Sora-промпт:**

```
A vertical 9:16 dramatic fashion editorial shot. A figure stands in a
dark, moody environment — perhaps a dimly lit lounge or a shadowy
architectural space with concrete walls and angular shadows. The figure
embodies Scorpio energy: powerful, magnetic, mysterious. The outfit: an
all-black ensemble with texture play — a fitted black leather jacket with
subtle matte-to-gloss contrasts, a black silk mock-neck top underneath
with visible fluid drape, slim black tailored trousers with a high waist,
and pointed black leather ankle boots with a low heel and silver hardware
detail. The single pop of color: a thin chain with a small deep-red
garnet pendant barely visible at the neckline. The lighting is extreme —
single hard light source from camera-left creating dramatic Rembrandt
lighting, half the face/outfit in deep shadow, half carved out in sharp
light. The figure's expression is intense and controlled, looking
slightly past camera. The camera slowly tracks from full-body to
medium close-up, passing through the texture details of each garment.
Price tags materialize in the shadows: "Кожаная куртка 9 800₽ WB",
"Шёлковый топ 3 200₽ Lamoda", "Брюки 4 500₽ Ozon", "Ботинки 6 200₽
WB", "Кулон 1 800₽ Ozon". Total: "25 500₽". Faint Scorpio constellation
visible as a watermark in the dark background. The mood is seductive,
powerful, dark luxury. 24fps, slow deliberate camera, rich shadow detail.
```

**Озвучка (ElevenLabs):**
```
Кожа. Шёлк. Чёрный на чёрном. Единственный цвет — гранат на шее.
Кожаная куртка — девять восемьсот, WB.
Шёлковый топ — три двести, Lamoda.
Брюки — четыре пятьсот, Ozon.
Ботинки — шесть двести, WB.
Двадцать пять тысяч. Скорпион одет. Мир предупреждён.
Какой знак следующий? Пишите в комменты.
```

---

---

# РОЛИК 12: «ДРЕСС vs подписчик — Battle за 5000₽»

**Формат:** Интерактивная серия «Battle»
**Хронометраж:** ~50 сек (4 клипа)
**Настроение:** соревновательное, динамичное, с интригой

---

### SHOT 1 — «Вызов» (начало battle)

**Sora-промпт:**

```
A vertical 9:16 dramatic versus-screen introduction. The frame is split
diagonally — top-left to bottom-right. Left side shows the DRESS figure
in its signature matte-black form with golden eyes, standing with arms
crossed in a dark luxury void with burgundy lighting. "ДРЕСС" is written
below in champagne gold. Right side shows a silhouette of a person
(generic young man outline, backlit so features aren't visible) against
a white background, with a question mark where the face would be.
"ПОДПИСЧИК" is written below in white. Between the two sides, along
the diagonal split, an animated "VS" pulses in fiery burgundy-to-gold
gradient, sending out spark particles along the dividing line. At the
bottom of frame: "БЮДЖЕТ: 5 000₽" in large bold text, and "КТО
ОДЕНЕТСЯ ЛУЧШЕ?" below it. The camera does a micro push-in. Both
sides have subtle movement — DRESS shifts weight confidently, the
silhouette's question mark rotates slowly. The energy is competitive
and exciting — think boxing match introduction or gaming tournament
bracket reveal. 24fps, dynamic but contained movement.
```

**Озвучка (ElevenLabs):**
```
ДРЕСС против подписчика. Пять тысяч рублей. Кто оденется лучше?
@username принял вызов. Посмотрим, на что способен человек против ИИ.
```

---

### SHOT 2 — «Образ подписчика» (показываем что собрал человек)

**Sora-промпт:**

```
A vertical 9:16 casual, authentic-feeling presentation shot. A real-
looking young man (early 20s) stands in a simple well-lit room with
white walls, presenting his outfit choice for the 5000₽ budget. He
wears: a grey basic crewneck sweatshirt, blue regular-fit jeans, and
grey-and-white running sneakers. The outfit is decent but unremarkable —
safe, expected, nothing wrong but nothing exciting. He does a casual
360-degree turn to show the outfit, with a slightly uncertain expression
as if thinking "is this good enough?" The camera is static, center-frame,
clean background. Floating price tags appear: "Свитшот 1 600₽", "Джинсы
2 200₽", "Кроссовки 1 800₽". Total: "5 600₽" in white (slightly over
budget — highlighted with a subtle red glow). A score panel appears on
the right side: ratings for different criteria: "Стиль: 5/10", "Бюджет:
4/10" (over budget), "Погода: 6/10", "Общий: 5/10" — each rating fills
in with a bar animation. The mood is fair but honest — it's okay, not
great. Even lighting, authentic YouTube-style self-filming energy. 24fps.
```

**Озвучка (ElevenLabs):**
```
Свитшот. Джинсы. Кроссовки. Классика? Да. Скучная? Тоже да.
И минус — бюджет превышен на шестьсот рублей.
Стиль — пять из десяти. Честный, но средний.
Теперь моя очередь.
```

---

### SHOT 3 — «Образ ДРЕСС» (что собрал AI)

**Sora-промпт:**

```
A vertical 9:16 premium fashion editorial shot — stark contrast to SHOT 2.
A dark luxury showroom void. An outfit assembled on an invisible form floats
center-frame, dramatically lit with the signature DRESS aesthetic. The outfit
for the same 5000₽ budget: a structured olive-green cotton overshirt/shacket
(shirt-jacket hybrid, trendy and versatile), a plain black fitted t-shirt
underneath, slim dark navy chinos with a clean hem, and white canvas minimal
sneakers (not running shoes — fashion sneakers). The outfit is lit with
three-point dramatic lighting: warm key from left, cool fill from right,
burgundy accent from behind creating the signature halo effect. Each piece
rotates slightly to show texture and fit. The camera does a slow vertical
tilt from shoes up to collar, pausing on details — the overshirt's texture,
the t-shirt's fit against the chinos' waistband, the sneakers' clean lines.
Price tags appear: "Овершот 1 800₽ WB", "Футболка 600₽ Ozon", "Чинос
1 500₽ WB", "Кеды 900₽ Lamoda". Total: "4 800₽" in champagne gold (UNDER
budget — highlighted with gold glow). Score panel: "Стиль: 8/10", "Бюджет:
10/10", "Погода: 8/10", "Общий: 8.5/10". Each bar fills dramatically,
clearly beating SHOT 2. 24fps, luxurious slow camera tilt.
```

**Озвучка (ElevenLabs):**
```
Овершот — тысяча восемьсот, WB. Тренд и функциональность.
Чёрная футболка — шестьсот, Ozon. Идеальная база.
Чинос — тысяча пятьсот, WB. Не джинсы. Это важно.
Кеды — девятьсот, Lamoda. Минимализм.
Итого: четыре тысячи восемьсот. В бюджет. С запасом.
Стиль — восемь из десяти. ДРЕСС не проигрывает.
```

---

### SHOT 4 — «Итог» (сравнение рядом + победитель)

**Sora-промпт:**

```
A vertical 9:16 dramatic comparison and verdict shot. Split screen: left
side shows the subscriber's outfit from SHOT 2 (grey sweatshirt, jeans,
running sneakers) in its simple white-room setting, with the score "5/10"
and "5 600₽" below. Right side shows DRESS's outfit from SHOT 3 in its
luxury-lit dark setting, with "8.5/10" and "4 800₽" below. The dividing
line is a thin burgundy bar. Both sides are visible for 3 seconds, then
the right side (DRESS) expands to fill the screen with a smooth wipe.
A large "ПОБЕДИТЕЛЬ: ДРЕСС" stamp appears in champagne gold with a
crown icon. The DRESS figure fades in below, doing a subtle victorious
gesture — a modest bow with one hand on chest. Then it looks directly
at camera and points at the viewer. Text appears: "Думаешь, ты
справишься лучше? Пиши в комменты — ДРЕСС примет вызов." Below:
Dresser logo and "Ссылка в био." The mood transitions from competitive
tension to playful invitation — engaging the audience to participate.
Golden confetti (clothing-shaped) gently falls. 24fps, smooth transitions.
```

**Озвучка (ElevenLabs):**
```
Пять тысяч шестьсот и пять из десяти — против четырёх тысяч восемьсот и восьми с половиной.
Дешевле. Стильнее. Точнее.
Победитель — ДРЕСС. Как обычно.
Но! Если ты думаешь, что справишься лучше — пиши в комменты.
ДРЕСС принимает любой вызов.
```

---

---

# Дополнительные промпты для визуальных элементов

## Фирменная заставка аккаунта (интро 3 сек)

**Sora-промпт:**

```
A vertical 9:16 ultra-short 3-second logo reveal animation. Pure black
void. From the darkness, burgundy particles swirl inward from all edges
of frame, converging at center. They compress and crystallize into the
word "DRESSER" in elegant serif typography, colored champagne gold.
Below the word, a thin burgundy line draws itself left to right like
a signature underline. The DRESS figure's golden eyes appear briefly
above the logo — just two glowing dots that blink once. The logo
pulses with a subtle warm glow. Micro gold particles drift upward from
the text like embers. The entire sequence is smooth, premium, and fast —
think luxury brand bumper. Black background with no other elements.
24fps, very smooth particle physics.
```

---

## Фирменная концовка (outro 3 сек)

**Sora-промпт:**

```
A vertical 9:16 ultra-short 3-second outro. The DRESSER logo in champagne
gold sits center-frame against a deep black background. Below it, clean
white text: "Ссылка в био." The DRESS figure's matte-black hand reaches
into frame from the bottom, makes a pointing gesture toward the text
"Ссылка в био", then a casual two-finger salute wave goodbye. The hand
retreats. The logo shimmers once with a burgundy highlight sweep (like
light passing across metal) and holds. Simple, clean, memorable. The hand
has the burgundy-glow edges that are DRESS's signature. 24fps, smooth
hand animation, minimal and effective.
```

---

## Переходные экраны между секциями

### «Следующий элемент» (для роликов со сборкой образа)

**Sora-промпт:**

```
A vertical 9:16 ultra-short 2-second transition. Black screen. A burgundy
horizontal line races across the frame from left to right at high speed,
leaving a golden particle trail. As it crosses, the previous scene is
wiped away and the new scene is revealed behind the line. The line itself
has a sharp leading edge and a soft dissipating tail of particles.
Motion blur on the line creates speed sensation. Think: premium fashion
show scene change meets digital glitch aesthetic. Minimal, fast, branded.
24fps, high-speed horizontal wipe.
```

---

---

# Чеклист производства на неделю (batch)

## Подготовка (воскресенье вечером)

```
□ Проверить погоду на неделю для «Утреннего ДРЕСС» (7 городов)
□ Мониторинг инфоповодов — выбрать 2-3 для «BREAKING ДРЕСС»
□ Выбрать «антилуки» для «Модной полиции» (3 шт)
□ Выбрать селебрити-образ для «Дорого vs WB»
□ Собрать запросы подписчиков для «Outfit Check»
```

## Batch-генерация (понедельник)

```
□ Сгенерировать все SHOTS через Sora (15-25 клипов на неделю)
□ Сгенерировать все озвучки через ElevenLabs
□ Собрать ролики в CapCut (добавить субтитры, музыку, переходы)
□ Сохранить готовые ролики в папку по дням
```

## Ежедневно

```
□ 08:00 — Утренний ДРЕСС (погода дня — генерируется утром)
□ 13:00 — Правило дня (из буфера)
□ 19:00 — Основной ролик дня (из буфера)
□ В течение дня — комментинг под чужими видео (20-30 шт)
□ Вечер — ответы на комментарии + видеоответы
```

---

# Советы по Sora для максимального качества

1. **Будь конкретен в промпте.** «Шерстяное пальто цвета верблюжьей шерсти длиной ниже колена» лучше, чем «красивое пальто».

2. **Камера = эмоция.** Dolly-in создаёт интимность. Tracking shot — энергию. Overhead — контроль. Orbital — роскошь.

3. **Меньше персонажей = лучше качество.** Один человек + одна среда = чёткий результат. Толпа = артефакты.

4. **Текстуры и материалы решают.** Указывай «matte-black», «polished leather», «chunky knit», «waxed cotton» — Sora рендерит текстуры отлично, если знает какие.

5. **Освещение делает 70% картинки.** Всегда указывай: направление, тип (spot / soft / rim), цвет, настроение.

6. **Style suffix — копипасть в каждый промпт.** Это держит визуальную целостность серии.

7. **Итерируй.** Один промпт — 3-4 генерации. Выбирай лучшую. Мелкие правки в промпте → большие изменения в результате.

8. **Клипы по 10-15 сек оптимальны.** 20 сек — максимум. Лучше 3 чистых клипа по 10 сек, чем 1 мутный на 20.
