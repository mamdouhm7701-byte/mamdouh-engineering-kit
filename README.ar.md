# عدة ممدوح الهندسية

هذه نسخة شخصية من Engineering Kit. المصدر الأصلي هو [plugin-engineering-kit](https://github.com/mohamed-elshaer/plugin-engineering-kit) بترخيص MIT. ملف `LICENSE` وإشعار حقوق النشر محفوظان في `NOTICE.md`.

العدة تساعد Cursor وCodex وClaude Code على العمل داخل مشروع قائم بأقل سياق ممكن، مع ذاكرة منفصلة لكل مشروع. لكل أداة أمر تثبيت مستقل.

## ماذا تفعل

- تختار أخف وضع يكفي للمهمة: `lite` أو `standard` أو `deep`.
- تبقي قاعدة واحدة دائمة التحميل: `rules/core-session.mdc`.
- تحمّل مهارات المكدس والاختبار والفهم العميق عند الحاجة فقط.
- تستعيد سياق الجلسة من ذاكرة المشروع، ثم تحدّث الملفات المتأثرة فقط في نهاية العمل.
- تفصل قواعد العمل والمهام ونتائج الاختبار بين المشاريع.
- تصنّف فشل الاختبار إلى عيب تطبيق مؤكد، أو عيب أتمتة، أو بيئة، أو بيانات اختبار، أو غير متحقق.

## ما أُعيد استخدامه

القواعد التفصيلية، ومهارات المشروع، ووكلاء المراجعة، وProject Intelligence، وDeep Project Intelligence، واختبارات المثبّت، وسكربتات Windows وmacOS بقيت من المستودع الأصلي بعد تغيير معرّف العدة إلى `mamdouh-engineering-kit`.

## ما تغيّر

- دُمجت قواعد التحميل الدائم من 14 ملفاً إلى قاعدة واحدة قصيرة. القواعد السابقة بقيت، وصارت تُحمَّل عند صلة المهمة.
- أُضيفت المهارتان `project-memory` و`qa-intelligence`.
- أُضيف دعم Codex عبر `~/.codex/AGENTS.md` و`~/.agents/skills`، من غير تعديل `config.toml`.
- أوامر التثبيت صارت تدعم `--dry-run` والنسخ الاحتياطي والتراجع وفحص الصحة وتهيئة مشروع و تعطيل قدرة.
- سكربت Windows لم يعد يثبّت Python تلقائياً. خطاف `post-merge` لم يعد يعيد التثبيت بعد `git pull`.
- خطاف `pre-push` لا يُثبَّت إلا إذا طُلب تجهيز الدفع صراحة.

## قياس السياق

القياس المتاح هنا حجم التعليمات الدائمة بالبايت، وليس نسبة توفير رموز مخترعة.

- قبل التعديل: 14 قاعدة `alwaysApply` بحجم 14994 بايت.
- بعد التعديل: قاعدة واحدة بحجم يطبعه `python3 scripts/measure_context.py`.

استخدام الرموز الفعلي يظهر فقط بعد تشغيل Cursor أو Codex على مهمة حقيقية. ذلك التشغيل غير منفّذ في هذا التسليم.

## الذاكرة والأوضاع

ذاكرة المشروع الاختيارية تكون تحت `docs/kit-memory/` فقط إذا لم توجد ملفات مكافئة. الأمر `init-project` لا يستبدل ملفاً موجوداً.

- `lite`: سؤال أو إصلاح صغير. الملفات المذكورة والتسليم السابق فقط.
- `standard`: ميزة أو إصلاح أو اختبار محدد أو مراجعة. الفهرس والمجلدات المتأثرة فقط.
- `deep`: اكتشاف أول، أو تعارض قواعد عمل، أو تغيير عالي المخاطر.

يمكن فرض الوضع يدوياً. العدة لا تبدّل النموذج تلقائياً.

## Cursor وCodex وClaude Code

- Cursor: القواعد والوكلاء من إضافة محلية، والمهارات من مجلد المهارات. هذا هو أسلوب المستودع الأصلي.
- Codex: التعليمات العامة من `AGENTS.md`، والمهارات من `.agents/skills` أو `~/.agents/skills`.

## التحقق

شغّل من جذر هذا المستودع:

```bash
python3 scripts/kit.py validate
python3 -m unittest discover -s tests -q
python3 scripts/measure_context.py
```

اختبارات التثبيت تستخدم مجلدات مؤقتة ولا تكتب في إعدادات الجهاز.

## التثبيت لاحقاً، بعد الموافقة فقط

لا تشغّل هذه الأوامر قبل موافقة صريحة.

```bash
python3 scripts/kit.py install --dry-run --cursor-home "$HOME/.cursor" --no-cursor-search
python3 scripts/kit.py install-codex --dry-run
python3 scripts/kit.py install-claude --dry-run
```

على ويندوز استخدم `python` بدل `python3`. احذف `--dry-run` من أمر الأداة المطلوبة للتثبيت أو التحديث. افتح جلسة Code محلية جديدة في Claude وجرّب `/senior-engineer-workflow`.

مسارات التثبيت

- `~/.cursor/plugins/local/mamdouh-engineering-kit/`
- `~/.cursor/skills/mamdouh-engineering-kit/`
- يستخدم Claude Code مجلدات `skills` و`agents` و`rules` داخل `~/.claude` ويترك `CLAUDE.md` كما هو.
- عند طلب Codex: `~/.codex/AGENTS.md` إذا كان غائباً أو ملكاً للعدة، و`~/.agents/skills/mamdouh-engineering-kit/`
- نسخة احتياطية تحت `~/.cursor/mamdouh-engineering-kit-backups/`

لا يعدّل `config.toml` ولا إعدادات Cursor العامة. التراجع:

```bash
python3 scripts/kit.py rollback --cursor-home "$HOME/.cursor"
python3 scripts/kit.py uninstall-claude
python3 scripts/kit.py uninstall-codex
python3 scripts/kit.py rollback-codex
```

المستودع الشخصي: `https://github.com/mamdouhm7701-byte/mamdouh-engineering-kit`

```bash
git clone https://github.com/mamdouhm7701-byte/mamdouh-engineering-kit.git
cd mamdouh-engineering-kit
```

لا تشغّل `installer/install.sh` أو `installer/install.ps1` قبل موافقة صريحة. المثبّت لا يثبّت Python ولا أي حزمة. إذا كانت العدة الأصلية مثبتة، يتوقف التثبيت حتى لا تُحمَّل القاعدتان معاً.

الدليل الأقصر موجود في [docs/USER-GUIDE.ar.md](docs/USER-GUIDE.ar.md).
