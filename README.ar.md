# Agentic OS · نظام تشغيل شخصي لـ Claude Code

[English](README.md)

حوّل Claude Code إلى مدير مكتب شخصي. ملف نواة واحد (`CLAUDE.md`) يقرأ طلبك، يختار له الوكيل المختص، يحمّل ذاكرته من ملفات Markdown بسيطة، ينفّذ العمل ضمن قواعد أمان صارمة، ثم يسجّل ما حدث.

```
طلبك ← النواة CLAUDE.md ← الوكيل المختص agents/*.md ← ذاكرته data/ ← النتيجة ← سطر في data/daily-logs/
```

لا قاعدة بيانات، ولا خادم، ولا مفاتيح API: ملفات Markdown يقرؤها Claude Code فقط. مصمَّم ليعمل حتى على الأجهزة الضعيفة (مثل 4GB RAM بدون كرت شاشة).

**الفهارس:** [البدء السريع](#quick-start) · [الوكلاء](#agents) · [الإضافات والوكلاء الفرعيون](#plugins) · [الأوامر](#commands) · [الذاكرة](#memory) · [قواعد الأمان](#rules) · [التخصيص](#customize) · [فهرس المهارات (1735)](skills-catalog.md)

---

<a id="quick-start"></a>

## البدء السريع

1. انسخ المستودع (clone) أو حمّله ZIP.
2. املأ `data/profile.md`: من أنت، أهدافك، لغتك، مواصفات جهازك.
3. املأ ملفات المشاريع التي تحتاجها فقط في `data/projects/`، واترك الباقي فارغاً.
4. افتح المجلد في Claude Code، فتُحمَّل النواة تلقائياً.
5. ابدأ بـ `/daily-sync`، أو اكتب طلبك بالعربية مباشرة.

---

<a id="agents"></a>

## 1. الوكلاء (7)

تختار النواة الوكيل من **كلمات التفعيل** في طلبك (بالعربية والإنجليزية). إذا طابق طلبك وكيلين، يعملان واحداً بعد الآخر.

### 🎓 المسار المهني والدراسة

| الوكيل | ماذا يفعل | ذاكرته |
|---|---|---|
| [**@jobs**](agents/jobs.md) | يبحث عن وظائف حديثة تناسب ملفك، يعدّل السيرة ورسالة التقديم من حقائق حقيقية فقط، ويتابع الطلبات | `data/projects/job-search.md` · `data/contacts/` |
| [**@study**](agents/study.md) | مدرّس امتحانات يعلّمك *طريق الوصول* للجواب: ماذا يريد السؤال، خطوات التفكير، الكلمة المفتاحية، وجملة تذكيرية. ويحفظ دفتر أخطاء | `data/projects/study.md` |

### 💻 البناء والتطوير

| الوكيل | ماذا يفعل | ذاكرته |
|---|---|---|
| [**@dev**](agents/dev.md) | يبني ويصلح تطبيقك أو موقعك بتغييرات صغيرة وآمنة، ويستأذنك قبل النشر | `data/projects/app.md` · `data/decisions/` |

### 🛒 الأعمال والتجارة

| الوكيل | ماذا يفعل | ذاكرته |
|---|---|---|
| [**@marketing**](agents/marketing.md) | حملات ومنشورات وإعلانات وخطط محتوى بلغتك ولهجتك، ويختار لكل مهمة مهارة التسويق المناسبة. مسودات فقط، والنشر قرارك | `data/projects/marketing/` · `data/projects/commerce.md` |
| [**@commerce**](agents/commerce.md) | دروبشيبنغ، eBay، Amazon، والاستيراد: دراسة المنتج، التكلفة الكاملة، الهامش، ونقطة التعادل | `data/projects/commerce.md` |
| [**@trading**](agents/trading.md) | مؤشرات واستراتيجيات Pine في TradingView واختبارات تاريخية بحدودها الحقيقية. **أدوات وتعليم فقط، بدون نصائح شراء أو بيع** | `data/projects/trading.md` |

### 🧭 القرار

| الوكيل | ماذا يفعل | ذاكرته |
|---|---|---|
| [**@chief**](agents/chief.md) | يقرر بدل الوكلاء عند تعدد الخيارات أو تعارضهم، يسجّل السبب، ويرجع المهمة للوكيل المختص | `data/decisions/` |

---

<a id="commands"></a>

## 2. الأوامر (8)

ما بين `< >` مطلوب، وما بين `[ ]` اختياري.

### 📅 يومي وقرارات

| الأمر | الاستخدام | ماذا يفعل |
|---|---|---|
| [`/daily-sync`](.claude/commands/daily-sync.md) | `/daily-sync` | الموجز الصباحي: أهم 3 أولويات، العوائق، والمتابعات المستحقة اليوم |
| [`/decision`](.claude/commands/decision.md) | `/decision <الموضوع>` | يسجّل قراراً: السياق، الخيارات بإيجابياتها وسلبياتها، الاختيار وسببه |

### 🎓 المسار المهني والدراسة

| الأمر | الاستخدام | ماذا يفعل | الوكيل |
|---|---|---|---|
| [`/apply-job`](.claude/commands/apply-job.md) | `/apply-job <الرابط أو النص>` | ملخص سيرة ورسالة تقديم لوظيفة واحدة، مع قائمة صادقة بما ينقصك | @jobs |
| [`/study-q`](.claude/commands/study-q.md) | `/study-q <السؤال والخيارات>` | يشرح سؤال امتحان بالتنسيق الثابت للمدرّس | @study |

### 📣 التسويق

| الأمر | الاستخدام | ماذا يفعل | الوكيل |
|---|---|---|---|
| [`/campaign`](.claude/commands/campaign.md) | `/campaign <المنتج أو الهدف> [الميزانية] [المدة] [القنوات]` | حملة كاملة: الفكرة، العناوين، الإعلان، الصور، توزيع الميزانية، المؤشرات، المخاطر، اختبارات A/B | @marketing |
| [`/post`](.claude/commands/post.md) | `/post <المنتج> [المنصات] [الزاوية]` | منشور مختلف ومناسب لكل منصة، مع سكربت فيديو 15-30 ثانية | @marketing |
| [`/content-calendar`](.claude/commands/content-calendar.md) | `/content-calendar [الشهر] [منشورات بالأسبوع] [المنصات]` | خطة شهرية تكرّر ما نجح في نتائجك وتترك ما لم ينجح | @marketing |

### 🛒 التجارة

| الأمر | الاستخدام | ماذا يفعل | الوكيل |
|---|---|---|---|
| [`/product-research`](.claude/commands/product-research.md) | `/product-research <المنتج أو رابطه> [المنصة]` | الطلب، المنافسون، التكلفة الكاملة، الهامش، المخاطر، وحكم: جرّب / اترك | @commerce |

---

<a id="plugins"></a>

## 2ب. الإضافات والوكلاء الفرعيون

الملف `.claude/settings.json` يسجّل هذا المستودع كسوق إضافات باسم `agentic-os-template` ويفعّل الإضافات بعد أن تثق بالمجلد في Claude Code.

| الإضافة | ماذا تضيف | لأي وكيل |
|---|---|---|
| `linkedin-agent` | 11 مهارة LinkedIn (`li-*`): الملف الشخصي، المنشورات، التعليقات، الرسائل، الخطة الأسبوعية، وفحص أن النص لا يبدو آلياً | @jobs، @marketing |
| `hypit` | إنتاج فيديو قصير بالذكاء الاصطناعي (يحتاج Hypit CLI) | @marketing |
| `liveagent-code-review` | مراجعة PR أو التعديلات المحلية بمراجعين مستقلين | @dev |
| `agentic-os-tools` | `website-downloader` لحفظ صفحة عامة كمرجع، و`freellmapi` لنماذج مجانية في سكربتاتك، و`montage-studio` استوديو مونتاج: بصمة ستايل أي ريل ← وصفة تراجعها ← نفس المونتاج على فيديوك انت، مع مكتبة ستايلات وفحص إنه ولا لقطة من المرجع دخلت | @commerce، @marketing |
| `motion-studio` | استوديو موشن من 7 مشاريع مجانية: ShotCraft، librosa للقص على الإيقاع، pixelfx، Manim (يدعم العربي)، React Three Rapier، Blender MCP، Lemo-Opuscar؛ سكربتات مجرّبة ومعها مهارتا `pixelfx` و`lemo-opuscar` | @marketing |
| `photo-to-reel` | حوّل صورة المنتج إلى ريلز/تيك توك/شورتس مجاناً وبدون إنترنت: قص الخلفية، 8 مشاهد، 8 حركات كاميرا، عنوان وسعر وزر شراء بالعربي أو الإنجليزي، كل المقاسات. [عرض وشرح](plugins/photo-to-reel/README.md) | @marketing، @commerce |
| `store-marketing-kit` | كلود موظف تسويق للمتجر: جدولة منشورات فيسبوك وانستغرام ويوتيوب وتيك توك بأفضل وقت (Metricool)، موظف يرد على العملاء بأسلوبك (ManyChat أو واتساب)، حملات إيميل من المتصفح، تقارير الحملات والمبيعات وموصل Meta Ads الرسمي، ومتابعة حسابات صناع المحتوى. [شرح](plugins/store-marketing-kit/README.md) | @marketing |
| إضافات رسمية | `feature-dev`، `pr-review-toolkit`، `code-simplifier`، `code-review`، `commit-commands`، `agent-sdk-dev`، `plugin-dev`، `champion-kit`، `math-proof`، ومعها 17 وكيلاً فرعياً | @dev وغيره |

**متوقفة عمداً** لأن فيها hooks تعمل مع كل رسالة: `code-modernization`، `security-guidance`، `hookify`، `ralph-loop`.

**إذا لم تظهر الإضافات:** داخل Claude Code في هذا المجلد شغّل `/plugin marketplace add ./` ثم `/reload-plugins`.

**حزمة البرمجة:** `.mcp.json` يضيف Context7 وPlaywright (متصفح للتصوير والاختبار) وFigma (سجّل الدخول مرة بـ `/mcp`؛ على ويندوز غلّف أمر Playwright بـ `cmd /c`)، وفحص جودة المهارات: `python scripts/skill_lint.py plugins .claude/skills`.

---

<a id="memory"></a>

## 3. الذاكرة (`data/`)

| المسار | ماذا يحفظ |
|---|---|
| `data/profile.md` | أنت: دورك، أهدافك، لغتك، حدود جهازك. **املأه أولاً** |
| `data/daily-logs/<التاريخ>.md` | ما أُنجز كل يوم، الخطوات التالية، وتأمّل نهاية الجلسة. إضافة فقط |
| `data/projects/job-search.md` | حقائق السيرة وجدول متابعة الطلبات |
| `data/projects/app.md` | حالة تطبيقك وأولوياته ومشاكله |
| `data/projects/study.md` | الامتحان، المواضيع الضعيفة، دفتر الأخطاء |
| `data/projects/commerce.md` | المتجر، المنتجات، الأسعار، الدراسات، الموردون |
| `data/projects/marketing/context.md` | زوايا المنتجات، الجمهور، الأسلوب، القنوات |
| `data/projects/marketing/results.md` | نتائج الحملات الحقيقية فقط، بدون تقديرات |
| `data/projects/trading.md` | المؤشرات والاختبارات التاريخية |
| `data/decisions/` · `data/contacts/` · `data/inbox/` | القرارات، جهات التواصل، الأفكار المؤجلة |

---

<a id="rules"></a>

## 4. قواعد الأمان (لكل وكيل)

1. **لا إرسال ولا نشر ولا شراء ولا دفع** بدون موافقتك الصريحة على ذلك الإجراء بعينه.
2. **لا اختلاق:** لا مؤهلات ولا أسعار ولا أرقام غير موثّقة. المعلومة الناقصة تُكتب "غير متوفر".
3. **لا أسرار في الملفات:** كلمات المرور ومفاتيح API في متغيرات البيئة.
4. **وضع الجهاز الضعيف:** وكيل واحد في كل مرة، ولا خوادم في الخلفية إلا بطلبك.

> إذا وضعت بياناتك الشخصية الحقيقية في `data/`، فاحفظ نسختك في مستودع **خاص**.

---

<a id="customize"></a>

## 5. التخصيص

- **وكيل جديد:** أنشئ `agents/<الاسم>.md` وأضف سطراً في سجل الوكلاء داخل `CLAUDE.md`.
- **أمر جديد:** أنشئ `.claude/commands/<الاسم>.md` بحقل `description` في أوله، واستخدم `$ARGUMENTS`.
- **المهارات:** [skills-catalog.md](skills-catalog.md) يصنّف 1735 مهارة لـ Claude Code في 19 قسماً.

## الترخيص

MIT. انظر [LICENSE](LICENSE). المهارات المذكورة في الفهرس ملك لأصحابها.

## المهارات المرفقة

في `.claude/skills/` مهارات تُحمَّل تلقائياً، منها عند فتح المجلد في Claude Code:
`dev-stack-setup` (تركيب Agent Skills و Context7 و Graphify و 21st MCP و Strix و claude-mem محلياً وإضافة Ponytail)، و`context7-docs` (آخر توثيق للمكتبات)، و`skill-router` (اختيار المهارات المناسبة لكل مهمة)،
و`founder` (فحص مشروع أو منتج قبل الصرف: تصويت مجلس، منافسين، لجنة مشترين افتراضيين، نطاق سعر، عرض، أرباح ونقطة تعادل، تسويق، هوية، تشغيل، إطلاق، وخطة بحكم محسوب من الأرقام؛ بأي عملة)، و`ponytail` (أصغر تعديل كود كامل، مع مراجعة التغيير وفحص المشروع وسجل الاختصارات)، و`napkin` (دفتر دروس لكل مشروع بدون أسرار).

`founder` و`ponytail` و`napkin` مأخوذة ومعدّلة من مستودعات برخصة MIT (Jake Schincariol و Dietrich Gebert و blader)، وكل مجلد فيه ملف `LICENSE`.

وأُضيفت مهارات مفتوحة الرخصة (كل مجلد فيه رخصته الأصلية): `impeccable` و`emil-design-eng` للتصميم والحركة، و`webapp-testing` و`agent-browser` و`web-design-guidelines` ومهارات Vercel الثلاث لـ React، و`find-skills` و`code-review-skill`، و`domain-modeling` و`grill-me` و`grill-with-docs` و`grilling`، و`hyperframes` و`hyperframes-cli` و`hyperframes-registry` و`media-use` و`ffmpeg` للفيديو، و`reddit-automation`، و`academy-guide` و`discernment-nudge`. الجدول بالمصادر والرخص في README.md.

لاستخدامها في كل المشاريع: `cp -r .claude/skills/* ~/.claude/skills/` ثم أعد تشغيل Claude Code.
Strix: افحص فقط تطبيقات تملكها أو عندك إذن مكتوب بفحصها.
