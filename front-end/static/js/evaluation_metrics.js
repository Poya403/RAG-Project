const METRICS = [
    {
        key: "accuracy",
        title: "صحت پاسخ",
        description: "میزان درستی اطلاعات ارائه‌شده",
        icon: "fa-bullseye"
    },
    {
        key: "relevance",
        title: "ارتباط پاسخ با سؤال",
        description: "میزان ارتباط پاسخ با درخواست کاربر",
        icon: "fa-link"
    },
    {
        key: "completeness",
        title: "کامل بودن پاسخ",
        description: "میزان پوشش نکات مورد انتظار",
        icon: "fa-list-check"
    },
    {
        key: "document_fidelity",
        title: "وفاداری به مستندات",
        description: "میزان انطباق پاسخ با منابع معتبر",
        icon: "fa-file-shield"
    },
    {
        key: "hallucination",
        title: "مقابله با توهم",
        description: "پرهیز از تولید اطلاعات نادرست",
        icon: "fa-shield-halved"
    },
    {
        key: "out_of_scope",
        title: "مدیریت سؤالات خارج از حوزه",
        description: "تشخیص سؤالات خارج از محدوده دانش",
        icon: "fa-filter-circle-xmark"
    },
    {
        key: "multi_part",
        title: "درک سؤالات چندبخشی و مبهم",
        description: "توانایی تحلیل سؤالات پیچیده",
        icon: "fa-brain"
    },
    {
        key: "memory",
        title: "عملکرد حافظه",
        description: "میزان استفاده صحیح از اطلاعات قبلی",
        icon: "fa-memory"
    },
    {
        key: "missing_info",
        title: "مدیریت اطلاعات ناموجود",
        description: "تشخیص و اعلام نبود اطلاعات کافی",
        icon: "fa-circle-info"
    },
    {
        key: "readability",
        title: "کیفیت نگارش و خوانایی",
        description: "وضوح، انسجام و خوانایی پاسخ",
        icon: "fa-pen-to-square"
    }
];