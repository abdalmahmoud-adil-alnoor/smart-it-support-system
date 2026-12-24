// Smart IT Support and Helpdesk System
// Developed by Abdalmahmoud Adil Alnoor Suliman
// عبدالمحمود عادل النور سليمان
"use strict";

const storageKey = "smartHelpdeskDemoV1";
const slaHours = { critical: 4, high: 8, medium: 24, low: 72 };
const CATEGORIES = ["network", "hardware", "software", "account", "email", "security", "printer", "other"];
const PRIORITIES = ["low", "medium", "high", "critical"];
const STATUSES = ["new", "open", "inProgress", "waiting", "resolved", "closed"];
const KEYWORDS = {
  network: ["wifi", "wi-fi", "internet", "network", "vpn", "router", "connection", "offline", "شبكة", "انترنت", "إنترنت", "واي فاي", "اتصال", "راوتر"],
  hardware: ["laptop", "screen", "keyboard", "mouse", "battery", "monitor", "جهاز", "شاشة", "لوحة مفاتيح", "بطارية", "حاسوب", "لابتوب"],
  software: ["install", "application", "software", "crash", "update", "excel", "office", "برنامج", "تطبيق", "تثبيت", "تحديث", "يتعطل"],
  account: ["password", "login", "account", "locked", "access", "permission", "كلمة المرور", "تسجيل الدخول", "حساب", "صلاحية", "مقفل"],
  email: ["email", "outlook", "mailbox", "inbox", "بريد", "ايميل", "إيميل", "رسائل"],
  security: ["virus", "malware", "phishing", "security", "suspicious", "hack", "فيروس", "أمن", "اختراق", "مشبوه", "تصيد"],
  printer: ["printer", "printing", "paper jam", "toner", "طابعة", "طباعة", "حبر", "ورق"]
};
const URGENT = ["urgent", "critical", "down", "outage", "cannot work", "stopped", "عاجل", "متوقف", "لا يعمل", "توقف", "حرج"];
const HIGH = ["important", "deadline", "today", "blocked", "مهم", "اليوم", "معطل"];

const I18N = {
  en: {
    brand: "Smart IT Support", tagline: "Helpdesk, SLA and knowledge in one place", developedBy: "Developed by",
    demoAccounts: "Demo accounts, one click", demoNote: "Honest demo data. Everything is saved only in your browser.",
    reset: "Reset demo", newTicket: "New ticket", footerNote: "Smart classification is transparent rule based scoring, not a fake AI claim.",
    dashboard: "Dashboard", tickets: "Tickets", create: "Create ticket", kb: "Knowledge base", analytics: "Analytics", notifications: "Notifications",
    dashSub: "Live helpdesk health, SLA risk and the work that needs attention first.",
    ticketsSub: "Search, filter and open any ticket to manage its full workflow.",
    createSub: "Describe the problem and get an instant category, priority and suggested solution.",
    kbSub: "Search trusted bilingual guides before opening a ticket.",
    analyticsSub: "Operational results calculated live from the current demo data.",
    notifSub: "Assignments, comments and status changes in one inbox.",
    heroTitle: "Resolve IT issues faster, with every deadline visible.",
    heroText: "A premium helpdesk for customers, agents and admins: smart ticket intake, SLA timers, assignment, comments, knowledge suggestions, satisfaction ratings and clear analytics.",
    totalTickets: "Total tickets", openTickets: "Open tickets", slaCompliance: "SLA compliance", avgRating: "Average rating",
    atRisk: "SLA at risk", breached: "SLA breached", resolved: "Resolved", kbArticles: "Knowledge articles",
    priorityQueue: "Priority queue", priorityQueueSub: "Highest priority and nearest SLA first.",
    categoryMix: "Tickets by category", statusMix: "Tickets by status", agentWorkload: "Agent workload",
    viewAll: "View all tickets", searchPlaceholder: "Search tickets, guides, references",
    allStatuses: "All statuses", allCategories: "All categories", allPriorities: "All priorities",
    searchTickets: "Search by title, reference or description", noTickets: "No tickets match these filters.",
    title: "Ticket title", titlePh: "Example: Wi-Fi keeps dropping in the meeting room",
    description: "Describe the problem", descPh: "What happened, when did it start, who is affected, and what have you tried?",
    category: "Category", priority: "Priority", autoSmart: "Use smart suggestion", submitTicket: "Submit ticket",
    smartPanel: "Smart suggestion", smartHint: "Rule based keyword scoring in Arabic and English. You can always override it.",
    confidence: "Confidence", suggestedCategory: "Suggested category", suggestedPriority: "Suggested priority",
    matchedTerms: "Matched terms", noneYet: "Start typing to see the suggestion", suggestedSolutions: "Suggested solutions",
    attachmentName: "Attachment name, optional metadata", attachmentPh: "screenshot.png",
    kbSearch: "Search guides in Arabic or English", helpful: "Helpful", markHelpful: "Mark helpful",
    noKb: "No guide matches your search. Try a shorter word.", readGuide: "Guide",
    byCategory: "By category", byPriority: "By priority", byStatus: "By status",
    resultsTitle: "Results from current data", resultsText: "These numbers are calculated from the tickets currently in this demo, including changes you make. They are not invented marketing metrics.",
    markAllRead: "Mark all read", noNotifications: "You have no notifications yet.",
    requester: "Requester", assignee: "Assignee", unassigned: "Unassigned", created: "Created", slaDeadline: "SLA deadline",
    timeLeft: "Time left", hours: "hours", overdue: "Overdue by", slaMet: "SLA met", attachments: "Attachments",
    comments: "Comments", addComment: "Add a comment", commentPh: "Write an update for the requester or agent",
    postComment: "Post comment", changeStatus: "Change status", assignTo: "Assign to", autoAssign: "Auto assign to least busy agent",
    rateTitle: "Rate your support experience", rateHint: "Available after the ticket is resolved or closed.",
    saveRating: "Save rating", yourRating: "Your rating", addAttachment: "Add attachment metadata",
    ticketCreated: "Ticket created successfully", statusUpdated: "Ticket status updated", commentAdded: "Comment added",
    assigned: "Ticket assigned", ratingSaved: "Thank you. Rating saved", attachmentAdded: "Attachment metadata added",
    switchedUser: "Switched demo account", demoReset: "Demo data restored", markedRead: "Notifications marked as read",
    helpfulSaved: "Thanks for your feedback", fillRequired: "Please add a title and a description",
    admin: "Admin", agent: "Agent", customer: "Customer",
    new: "New", open: "Open", inProgress: "In progress", waiting: "Waiting", resolvedStatus: "Resolved", closed: "Closed",
    low: "Low", medium: "Medium", high: "High", critical: "Critical",
    network: "Network", hardware: "Hardware", software: "Software", account: "Account", email: "Email",
    security: "Security", printer: "Printer", other: "Other",
    demoData: "Demo data", liveDemo: "Live demo", workflow: "Status workflow", close: "Close",
    firstResponseGoal: "SLA targets: critical 4h, high 8h, medium 24h, low 72h",
    kbFirst: "Try a suggested guide first. It may solve the issue without waiting."
  },
  ar: {
    brand: "الدعم الفني الذكي", tagline: "مكتب المساعدة واتفاقية الخدمة والمعرفة في مكان واحد", developedBy: "تطوير",
    demoAccounts: "حسابات تجريبية بنقرة واحدة", demoNote: "بيانات تجريبية صادقة. كل شيء يحفظ في متصفحك فقط.",
    reset: "إعادة التجربة", newTicket: "تذكرة جديدة", footerNote: "التصنيف الذكي يعتمد على قواعد واضحة لتقييم الكلمات، وليس ادعاء ذكاء اصطناعي وهمي.",
    dashboard: "لوحة المعلومات", tickets: "التذاكر", create: "إنشاء تذكرة", kb: "قاعدة المعرفة", analytics: "التحليلات", notifications: "الإشعارات",
    dashSub: "صحة مكتب المساعدة ومخاطر اتفاقية الخدمة والعمل الذي يحتاج انتباها أولا.",
    ticketsSub: "ابحث وصف وافتح أي تذكرة لإدارة سير عملها الكامل.",
    createSub: "صف المشكلة واحصل فورا على التصنيف والأولوية والحل المقترح.",
    kbSub: "ابحث في أدلة موثوقة بالعربية والإنجليزية قبل فتح تذكرة.",
    analyticsSub: "نتائج تشغيلية تحسب مباشرة من بيانات التجربة الحالية.",
    notifSub: "التعيينات والتعليقات وتغيرات الحالة في صندوق واحد.",
    heroTitle: "حل مشاكل تقنية المعلومات أسرع، مع وضوح كل موعد نهائي.",
    heroText: "مكتب مساعدة احترافي للعملاء والفنيين والمشرفين: استقبال ذكي للتذاكر ومؤقتات اتفاقية خدمة وتعيين وتعليقات واقتراحات معرفة وتقييم رضا وتحليلات واضحة.",
    totalTickets: "كل التذاكر", openTickets: "التذاكر المفتوحة", slaCompliance: "الالتزام باتفاقية الخدمة", avgRating: "متوسط التقييم",
    atRisk: "قريبة من تجاوز الموعد", breached: "تجاوزت الموعد", resolved: "تم حلها", kbArticles: "مقالات المعرفة",
    priorityQueue: "قائمة الأولويات", priorityQueueSub: "الأولوية الأعلى والموعد الأقرب أولا.",
    categoryMix: "التذاكر حسب التصنيف", statusMix: "التذاكر حسب الحالة", agentWorkload: "عبء عمل الفنيين",
    viewAll: "عرض كل التذاكر", searchPlaceholder: "ابحث في التذاكر والأدلة والمراجع",
    allStatuses: "كل الحالات", allCategories: "كل التصنيفات", allPriorities: "كل الأولويات",
    searchTickets: "ابحث بالعنوان أو المرجع أو الوصف", noTickets: "لا توجد تذاكر مطابقة لهذه المرشحات.",
    title: "عنوان التذكرة", titlePh: "مثال: الواي فاي ينقطع باستمرار في غرفة الاجتماعات",
    description: "صف المشكلة", descPh: "ماذا حدث ومتى بدأ ومن المتأثر وماذا جربت؟",
    category: "التصنيف", priority: "الأولوية", autoSmart: "استخدام الاقتراح الذكي", submitTicket: "إرسال التذكرة",
    smartPanel: "الاقتراح الذكي", smartHint: "تقييم كلمات بقواعد واضحة بالعربية والإنجليزية. يمكنك تغييره دائما.",
    confidence: "الثقة", suggestedCategory: "التصنيف المقترح", suggestedPriority: "الأولوية المقترحة",
    matchedTerms: "الكلمات المطابقة", noneYet: "ابدأ الكتابة لعرض الاقتراح", suggestedSolutions: "الحلول المقترحة",
    attachmentName: "اسم المرفق، بيانات اختيارية", attachmentPh: "screenshot.png",
    kbSearch: "ابحث في الأدلة بالعربية أو الإنجليزية", helpful: "مفيد", markHelpful: "تقييم كمفيد",
    noKb: "لا يوجد دليل مطابق لبحثك. جرب كلمة أقصر.", readGuide: "الدليل",
    byCategory: "حسب التصنيف", byPriority: "حسب الأولوية", byStatus: "حسب الحالة",
    resultsTitle: "النتائج من البيانات الحالية", resultsText: "تحسب هذه الأرقام من التذاكر الموجودة حاليا في التجربة، بما فيها تغييراتك. ليست أرقاما تسويقية مخترعة.",
    markAllRead: "تعليم الكل كمقروء", noNotifications: "ليس لديك إشعارات بعد.",
    requester: "صاحب الطلب", assignee: "المسؤول", unassigned: "غير معينة", created: "تاريخ الإنشاء", slaDeadline: "موعد اتفاقية الخدمة",
    timeLeft: "الوقت المتبقي", hours: "ساعة", overdue: "تجاوزت بمقدار", slaMet: "تم الالتزام بالموعد", attachments: "المرفقات",
    comments: "التعليقات", addComment: "إضافة تعليق", commentPh: "اكتب تحديثا لصاحب الطلب أو الفني",
    postComment: "نشر التعليق", changeStatus: "تغيير الحالة", assignTo: "تعيين إلى", autoAssign: "تعيين تلقائي للأقل انشغالا",
    rateTitle: "قيم تجربة الدعم", rateHint: "متاح بعد حل التذكرة أو إغلاقها.",
    saveRating: "حفظ التقييم", yourRating: "تقييمك", addAttachment: "إضافة بيانات مرفق",
    ticketCreated: "تم إنشاء التذكرة بنجاح", statusUpdated: "تم تحديث حالة التذكرة", commentAdded: "تمت إضافة التعليق",
    assigned: "تم تعيين التذكرة", ratingSaved: "شكرا لك. تم حفظ التقييم", attachmentAdded: "تمت إضافة بيانات المرفق",
    switchedUser: "تم تبديل الحساب التجريبي", demoReset: "تمت استعادة البيانات التجريبية", markedRead: "تم تعليم الإشعارات كمقروءة",
    helpfulSaved: "شكرا لملاحظتك", fillRequired: "يرجى إضافة عنوان ووصف",
    admin: "مشرف", agent: "فني", customer: "عميل",
    new: "جديدة", open: "مفتوحة", inProgress: "قيد المعالجة", waiting: "بالانتظار", resolvedStatus: "تم حلها", closed: "مغلقة",
    low: "منخفضة", medium: "متوسطة", high: "عالية", critical: "حرجة",
    network: "الشبكة", hardware: "الأجهزة", software: "البرامج", account: "الحساب", email: "البريد",
    security: "الأمن", printer: "الطابعة", other: "أخرى",
    demoData: "بيانات تجريبية", liveDemo: "تجربة مباشرة", workflow: "سير الحالة", close: "إغلاق",
    firstResponseGoal: "أهداف اتفاقية الخدمة: حرجة 4 ساعات، عالية 8، متوسطة 24، منخفضة 72",
    kbFirst: "جرب الدليل المقترح أولا. قد يحل المشكلة دون انتظار."
  }
};

function hoursAgo(h) { return new Date(Date.now() - h * 3600000).toISOString(); }
function seedState() {
  const users = [
    { id: 1, name: "Demo Admin", nameAr: "مشرف تجريبي", email: "admin@demo.local", role: "admin" },
    { id: 2, name: "Demo Agent Sara", nameAr: "الفنية سارة", email: "agent@demo.local", role: "agent" },
    { id: 3, name: "Demo Agent Omar", nameAr: "الفني عمر", email: "agent2@demo.local", role: "agent" },
    { id: 4, name: "Demo Customer", nameAr: "عميل تجريبي", email: "customer@demo.local", role: "customer" }
  ];
  const mk = (id, title, titleAr, desc, descAr, category, priority, status, assigneeId, age, rating) => ({
    id, reference: "HD-" + (2400 + id), title, titleAr, description: desc, descriptionAr: descAr,
    category, priority, status, requesterId: 4, assigneeId, createdAt: hoursAgo(age),
    resolvedAt: (status === "resolved" || status === "closed") ? hoursAgo(Math.max(1, age - 3)) : null,
    rating: rating || null, ratingComment: rating ? "Demo rating" : "",
    comments: [], attachments: []
  });
  const tickets = [
    mk(1, "Wi-Fi keeps dropping in meeting room", "الواي فاي ينقطع في غرفة الاجتماعات", "Demo ticket. The wifi network disconnects every few minutes during meetings.", "تذكرة تجريبية. شبكة الواي فاي تنقطع كل بضع دقائق أثناء الاجتماعات.", "network", "high", "inProgress", 2, 3),
    mk(2, "Password locked after travel", "كلمة المرور مقفلة بعد السفر", "Demo ticket. My account is locked and I cannot login.", "تذكرة تجريبية. حسابي مقفل ولا أستطيع تسجيل الدخول.", "account", "medium", "open", 2, 6),
    mk(3, "Outlook inbox not updating", "بريد أوتلوك لا يتحدث", "Demo ticket. Email stopped syncing this morning.", "تذكرة تجريبية. توقفت مزامنة البريد هذا الصباح.", "email", "medium", "waiting", 3, 10),
    mk(4, "Printer paper jam on floor two", "انحشار ورق الطابعة في الطابق الثاني", "Demo ticket. Printer shows paper jam and toner warning.", "تذكرة تجريبية. الطابعة تعرض انحشار ورق وتحذير حبر.", "printer", "low", "new", null, 2),
    mk(5, "Suspicious email with invoice", "بريد مشبوه مع فاتورة", "Demo ticket. A suspicious phishing email arrived, urgent review please.", "تذكرة تجريبية. وصل بريد تصيد مشبوه ويحتاج مراجعة عاجلة.", "security", "critical", "inProgress", 3, 1),
    mk(6, "Excel crashes on large file", "إكسل يتعطل مع ملف كبير", "Demo ticket. The application crashes when opening the monthly report.", "تذكرة تجريبية. التطبيق يتعطل عند فتح التقرير الشهري.", "software", "medium", "resolved", 2, 30, 5),
    mk(7, "Laptop battery drains fast", "بطارية اللابتوب تنفد بسرعة", "Demo ticket. Battery lasts one hour only.", "تذكرة تجريبية. البطارية تدوم ساعة واحدة فقط.", "hardware", "low", "resolved", 3, 50, 4),
    mk(8, "VPN cannot connect from home", "الشبكة الخاصة لا تتصل من المنزل", "Demo ticket. VPN connection fails and I cannot work remotely today.", "تذكرة تجريبية. اتصال الشبكة الخاصة يفشل ولا أستطيع العمل عن بعد اليوم.", "network", "high", "new", null, 1),
    mk(9, "Install approved design software", "تثبيت برنامج تصميم معتمد", "Demo ticket. Please install the approved application for the new project.", "تذكرة تجريبية. يرجى تثبيت التطبيق المعتمد للمشروع الجديد.", "software", "low", "open", 2, 20),
    mk(10, "Monitor flickers after update", "الشاشة تومض بعد التحديث", "Demo ticket. The monitor screen flickers after the driver update.", "تذكرة تجريبية. شاشة العرض تومض بعد تحديث التعريف.", "hardware", "medium", "closed", 3, 80, 5)
  ];
  tickets[0].comments = [
    { id: 1, authorId: 2, body: "Demo comment. Checking the access point logs now.", bodyAr: "تعليق تجريبي. أتحقق من سجلات نقطة الوصول الآن.", createdAt: hoursAgo(2) },
    { id: 2, authorId: 4, body: "Demo comment. It dropped again at the start of the meeting.", bodyAr: "تعليق تجريبي. انقطع مجددا في بداية الاجتماع.", createdAt: hoursAgo(1) }
  ];
  tickets[0].attachments = [{ filename: "wifi-log-demo.txt", sizeBytes: 18432, contentType: "text/plain" }];
  const kb = [
    ["Reset your password safely", "إعادة تعيين كلمة المرور بأمان", "Open the account portal, choose forgot password, verify your identity, then set a strong unique password and sign in again.", "افتح بوابة الحساب واختر نسيت كلمة المرور وتحقق من هويتك ثم عين كلمة مرور قوية وفريدة وسجل الدخول مجددا.", "account", "password login account كلمة المرور حساب"],
    ["Fix Wi-Fi connection drops", "إصلاح انقطاع الواي فاي", "Restart the router, forget and rejoin the network, move closer to the access point, and update the wireless driver.", "أعد تشغيل الراوتر واحذف الشبكة ثم انضم إليها مجددا واقترب من نقطة الوصول وحدث تعريف الشبكة اللاسلكية.", "network", "wifi internet network router واي فاي شبكة"],
    ["Outlook is not receiving email", "أوتلوك لا يستقبل البريد", "Check mailbox storage, work offline mode, junk folder, and account sync settings, then restart Outlook.", "تحقق من مساحة صندوق البريد ووضع عدم الاتصال ومجلد الرسائل غير المرغوبة وإعدادات المزامنة ثم أعد تشغيل أوتلوك.", "email", "outlook email mailbox inbox بريد"],
    ["Printer paper jam checklist", "قائمة إصلاح انحشار ورق الطابعة", "Turn the printer off, remove jammed paper gently in the feed direction, check toner, and print a test page.", "أوقف الطابعة وأزل الورق المنحشر بلطف باتجاه التغذية وتحقق من الحبر واطبع صفحة اختبار.", "printer", "printer printing paper jam toner طابعة طباعة"],
    ["Report a suspicious message", "الإبلاغ عن رسالة مشبوهة", "Do not click links or open attachments. Forward the message to the security team and delete it from your inbox.", "لا تنقر الروابط ولا تفتح المرفقات. حول الرسالة إلى فريق الأمن واحذفها من صندوق الوارد.", "security", "phishing virus security suspicious فيروس أمن"],
    ["Laptop screen stays black", "شاشة اللابتوب سوداء", "Hold power for ten seconds, connect the charger, try an external monitor, and note any beep or light pattern for the agent.", "اضغط زر الطاقة عشر ثوان ووصل الشاحن وجرب شاشة خارجية وسجل أي صوت أو نمط إضاءة للفني.", "hardware", "laptop screen monitor battery لابتوب شاشة"],
    ["Install approved software", "تثبيت برنامج معتمد", "Use the company software catalog, confirm the version, restart after installation, and keep the installer log if it fails.", "استخدم كتالوج برامج الشركة وتأكد من الإصدار وأعد التشغيل بعد التثبيت واحتفظ بسجل التثبيت عند الفشل.", "software", "install software application update برنامج تثبيت"],
    ["VPN connection guide", "دليل اتصال الشبكة الخاصة", "Connect to stable internet first, sign in to VPN with multifactor approval, and reconnect if your IP address changes.", "اتصل بانترنت مستقر أولا وسجل الدخول إلى الشبكة الخاصة مع التحقق متعدد العوامل وأعد الاتصال عند تغير عنوانك.", "network", "vpn network connection شبكة اتصال"]
  ].map((a, i) => ({ id: i + 1, titleEn: a[0], titleAr: a[1], bodyEn: a[2], bodyAr: a[3], category: a[4], tags: a[5], helpful: 12 - i }));
  return {
    lang: "en", theme: "light", currentUserId: 1, view: "dashboard", users, tickets, kb,
    notifications: [
      { id: 1, userId: 1, titleEn: "Critical demo ticket created", titleAr: "تم إنشاء تذكرة تجريبية حرجة", bodyEn: "HD-2405 needs security review.", bodyAr: "HD-2405 تحتاج مراجعة أمنية.", read: false, createdAt: hoursAgo(1) },
      { id: 2, userId: 2, titleEn: "Ticket assigned to you", titleAr: "تم تعيين تذكرة لك", bodyEn: "HD-2401 Wi-Fi keeps dropping.", bodyAr: "HD-2401 الواي فاي ينقطع.", read: false, createdAt: hoursAgo(2) },
      { id: 3, userId: 4, titleEn: "Your ticket was resolved", titleAr: "تم حل تذكرتك", bodyEn: "HD-2406 is ready for your rating.", bodyAr: "HD-2406 جاهزة لتقييمك.", read: false, createdAt: hoursAgo(4) }
    ],
    nextTicketId: 11, nextNotificationId: 4
  };
}

let state;
try { state = JSON.parse(localStorage.getItem(storageKey)) || seedState(); }
catch (e) { state = seedState(); }
let filters = { status: "", category: "", priority: "", search: "" };
let kbSearch = "";
let selectedTicketId = null;
let draftRating = 0;

const $ = (s) => document.querySelector(s);
const t = (key) => (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;
const esc = (v) => String(v == null ? "" : v).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const currentUser = () => state.users.find((u) => u.id === state.currentUserId) || state.users[0];
const userById = (id) => state.users.find((u) => u.id === id);
const userName = (u) => u ? (state.lang === "ar" ? u.nameAr : u.name) : t("unassigned");
const ticketTitle = (x) => state.lang === "ar" && x.titleAr ? x.titleAr : x.title;
const ticketDesc = (x) => state.lang === "ar" && x.descriptionAr ? x.descriptionAr : x.description;
const statusLabel = (s) => t(s === "resolved" ? "resolvedStatus" : s);
function save() { localStorage.setItem(storageKey, JSON.stringify(state)); }
function toast(msg) {
  const el = $("#toast"); el.textContent = msg; el.classList.remove("hidden");
  clearTimeout(toast.timer); toast.timer = setTimeout(() => el.classList.add("hidden"), 3200);
}
function classify(text) {
  const low = String(text || "").toLowerCase();
  let best = "other", bestScore = 0, total = 0, matched = [];
  for (const cat of Object.keys(KEYWORDS)) {
    const hits = KEYWORDS[cat].filter((w) => low.includes(w.toLowerCase()));
    total += hits.length;
    if (hits.length > bestScore) { best = cat; bestScore = hits.length; matched = hits; }
  }
  let priority = "medium";
  if (URGENT.some((w) => low.includes(w))) priority = ["down", "outage", "متوقف", "توقف"].some((w) => low.includes(w)) ? "critical" : "high";
  else if (HIGH.some((w) => low.includes(w)) || best === "security") priority = "high";
  const confidence = bestScore ? Math.min(98, Math.round(55 + 45 * bestScore / Math.max(total, 1))) : 35;
  return { category: best, priority, confidence, matched };
}
function suggestKb(text, limit) {
  const q = String(text || "").toLowerCase();
  const cat = classify(text).category;
  const scored = state.kb.map((a) => {
    const hay = (a.titleEn + " " + a.titleAr + " " + a.bodyEn + " " + a.bodyAr + " " + a.tags).toLowerCase();
    let score = a.category === cat ? 2 : 0;
    q.split(/\s+/).filter((w) => w.length > 2).forEach((w) => { if (hay.includes(w)) score += 1; });
    return { a, score };
  }).filter((x) => x.score > 0).sort((x, y) => y.score - x.score);
  return scored.slice(0, limit || 3).map((x) => x.a);
}
function slaInfo(ticket) {
  const deadline = new Date(ticket.createdAt).getTime() + slaHours[ticket.priority] * 3600000;
  const done = ticket.status === "resolved" || ticket.status === "closed";
  const end = done && ticket.resolvedAt ? new Date(ticket.resolvedAt).getTime() : Date.now();
  const hoursLeft = (deadline - end) / 3600000;
  return { deadline: new Date(deadline), hoursLeft, done, breached: !done && hoursLeft < 0, atRisk: !done && hoursLeft >= 0 && hoursLeft <= 2, met: done && hoursLeft >= 0 };
}
function analytics() {
  const tickets = state.tickets;
  const resolved = tickets.filter((x) => x.status === "resolved" || x.status === "closed");
  const ratings = tickets.filter((x) => x.rating).map((x) => x.rating);
  const countBy = (field) => tickets.reduce((acc, x) => { acc[x[field]] = (acc[x[field]] || 0) + 1; return acc; }, {});
  return {
    total: tickets.length, open: tickets.length - resolved.length, resolved: resolved.length,
    byStatus: countBy("status"), byCategory: countBy("category"), byPriority: countBy("priority"),
    avgRating: ratings.length ? (ratings.reduce((a, b) => a + b, 0) / ratings.length) : 0,
    rated: ratings.length,
    slaCompliance: resolved.length ? Math.round(1000 * resolved.filter((x) => slaInfo(x).met).length / resolved.length) / 10 : 100,
    breached: tickets.filter((x) => slaInfo(x).breached).length,
    atRisk: tickets.filter((x) => slaInfo(x).atRisk).length,
    workload: state.users.filter((u) => u.role !== "customer").map((u) => ({
      user: u, count: tickets.filter((x) => x.assigneeId === u.id && x.status !== "resolved" && x.status !== "closed").length
    }))
  };
}
function visibleTickets() {
  const user = currentUser();
  return state.tickets.filter((x) => user.role !== "customer" || x.requesterId === user.id);
}
function notify(userId, titleEn, titleAr, bodyEn, bodyAr) {
  if (!userId) return;
  state.notifications.unshift({ id: state.nextNotificationId++, userId, titleEn, titleAr, bodyEn, bodyAr, read: false, createdAt: new Date().toISOString() });
}
function fmtDate(iso) {
  return new Intl.DateTimeFormat(state.lang === "ar" ? "ar-SA" : "en-GB", { dateStyle: "medium", timeStyle: "short" }).format(new Date(iso));
}
function slaBadge(ticket) {
  const s = slaInfo(ticket);
  if (s.done) return `<span class="badge ${s.met ? "green" : "red"}">${t("slaMet")}: ${s.met ? "✓" : "✕"}</span>`;
  if (s.breached) return `<span class="badge red">${t("overdue")} ${Math.abs(s.hoursLeft).toFixed(1)} ${t("hours")}</span>`;
  return `<span class="badge ${s.atRisk ? "amber" : "green"}">${t("timeLeft")} ${s.hoursLeft.toFixed(1)} ${t("hours")}</span>`;
}
function ticketCard(ticket) {
  return `<button class="ticket" data-open-ticket="${ticket.id}">
    <span class="pri-dot pri-${ticket.priority}"></span>
    <span><span class="ref">${esc(ticket.reference)} · ${t("demoData")}</span><h4>${esc(ticketTitle(ticket))}</h4>
    <p>${esc(ticketDesc(ticket))}</p></span>
    <span class="badges"><span class="badge">${statusLabel(ticket.status)}</span>
    <span class="badge gray">${t(ticket.category)}</span><span class="badge gray">${t(ticket.priority)}</span>${slaBadge(ticket)}</span>
  </button>`;
}
function bars(data, keys, labelFn) {
  const max = Math.max(1, ...keys.map((k) => data[k] || 0));
  return keys.map((k) => `<div class="bar-row"><span>${esc(labelFn(k))}</span>
    <span class="bar"><i style="width:${Math.round(100 * (data[k] || 0) / max)}%"></i></span><b>${data[k] || 0}</b></div>`).join("");
}
function renderChrome() {
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === "ar" ? "rtl" : "ltr";
  document.body.classList.toggle("dark", state.theme === "dark");
  document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
  $("#langToggle").textContent = state.lang === "ar" ? "English" : "العربية";
  $("#globalSearch").placeholder = t("searchPlaceholder");
  const user = currentUser();
  $("#userName").textContent = userName(user);
  $("#userRole").textContent = t(user.role) + " · " + user.email;
  $("#userAvatar").textContent = userName(user).trim().charAt(0).toUpperCase();
  const unread = state.notifications.filter((n) => n.userId === user.id && !n.read).length;
  $("#bellCount").textContent = unread || "";
  const a = analytics();
  const nav = [
    ["dashboard", "▦", t("dashboard"), ""], ["tickets", "🎫", t("tickets"), a.open],
    ["create", "＋", t("create"), ""], ["kb", "📚", t("kb"), state.kb.length],
    ["analytics", "📊", t("analytics"), ""], ["notifications", "🔔", t("notifications"), unread || ""]
  ];
  $("#mainNav").innerHTML = nav.map((n) =>
    `<button class="${state.view === n[0] ? "active" : ""}" data-view="${n[0]}"><span>${n[1]}</span>${n[2]}${n[3] !== "" ? `<span class="count">${n[3]}</span>` : ""}</button>`).join("");
  $("#demoAccounts").innerHTML = state.users.map((u) =>
    `<button class="demo-btn ${u.id === user.id ? "active" : ""}" data-switch-user="${u.id}">
      <span>${esc(userName(u))}<br><small>${esc(u.email)}</small></span><b>${t(u.role)}</b></button>`).join("");
  const titles = { dashboard: [t("dashboard"), t("dashSub")], tickets: [t("tickets"), t("ticketsSub")],
    create: [t("create"), t("createSub")], kb: [t("kb"), t("kbSub")],
    analytics: [t("analytics"), t("analyticsSub")], notifications: [t("notifications"), t("notifSub")] };
  $("#pageTitle").textContent = titles[state.view][0];
  $("#pageSubtitle").textContent = titles[state.view][1];
  document.querySelectorAll(".view").forEach((v) => v.classList.toggle("hidden", v.id !== "view-" + state.view));
}
function renderDashboard() {
  const a = analytics();
  const queue = visibleTickets().filter((x) => x.status !== "resolved" && x.status !== "closed")
    .sort((x, y) => PRIORITIES.indexOf(y.priority) - PRIORITIES.indexOf(x.priority) || slaInfo(x).hoursLeft - slaInfo(y).hoursLeft).slice(0, 5);
  $("#view-dashboard").innerHTML = `
    <div class="hero"><div><span class="badge">${t("liveDemo")} · ${t("demoData")}</span>
      <h3>${t("heroTitle")}</h3><p>${t("heroText")}</p><p style="margin-top:12px"><b>${t("firstResponseGoal")}</b></p></div>
      <div class="hero-stats">
        <div class="hero-stat"><b>${a.total}</b><span>${t("totalTickets")}</span></div>
        <div class="hero-stat"><b>${a.open}</b><span>${t("openTickets")}</span></div>
        <div class="hero-stat"><b>${a.slaCompliance}%</b><span>${t("slaCompliance")}</span></div>
        <div class="hero-stat"><b>${a.avgRating ? a.avgRating.toFixed(1) + " ★" : "-"}</b><span>${t("avgRating")}</span></div>
      </div></div>
    <div class="grid kpis">
      ${[["🎫", a.open, t("openTickets")], ["⏱", a.atRisk, t("atRisk")], ["🚨", a.breached, t("breached")], ["📚", state.kb.length, t("kbArticles")]]
        .map((k) => `<div class="card kpi"><div><b>${k[1]}</b><span>${k[2]}</span></div><div class="icon">${k[0]}</div></div>`).join("")}
    </div>
    <div class="grid two">
      <div class="card"><h3>${t("priorityQueue")}</h3><p class="muted">${t("priorityQueueSub")}</p>
        <div class="ticket-list">${queue.map(ticketCard).join("") || `<div class="empty">${t("noTickets")}</div>`}</div>
        <p><button class="secondary" data-view="tickets">${t("viewAll")}</button></p></div>
      <div class="card"><h3>${t("categoryMix")}</h3>${bars(a.byCategory, CATEGORIES, (k) => t(k))}
        <h3 style="margin-top:22px">${t("agentWorkload")}</h3>
        ${a.workload.map((w) => `<div class="bar-row"><span>${esc(userName(w.user))}</span><span class="bar"><i style="width:${Math.min(100, w.count * 25)}%"></i></span><b>${w.count}</b></div>`).join("")}
      </div>
    </div>`;
}
function renderTickets() {
  let list = visibleTickets();
  if (filters.status) list = list.filter((x) => x.status === filters.status);
  if (filters.category) list = list.filter((x) => x.category === filters.category);
  if (filters.priority) list = list.filter((x) => x.priority === filters.priority);
  if (filters.search) {
    const q = filters.search.toLowerCase();
    list = list.filter((x) => (x.title + x.titleAr + x.description + x.descriptionAr + x.reference).toLowerCase().includes(q));
  }
  list.sort((x, y) => y.id - x.id);
  const options = (items, current, allLabel, labelFn) =>
    `<option value="">${allLabel}</option>` + items.map((i) => `<option value="${i}" ${i === current ? "selected" : ""}>${labelFn(i)}</option>`).join("");
  $("#view-tickets").innerHTML = `<div class="card">
    <div class="filters">
      <input id="ticketSearch" type="search" placeholder="${t("searchTickets")}" value="${esc(filters.search)}">
      <select id="filterStatus">${options(STATUSES, filters.status, t("allStatuses"), statusLabel)}</select>
      <select id="filterCategory">${options(CATEGORIES, filters.category, t("allCategories"), (k) => t(k))}</select>
      <select id="filterPriority">${options(PRIORITIES, filters.priority, t("allPriorities"), (k) => t(k))}</select>
    </div>
    <div class="ticket-list">${list.map(ticketCard).join("") || `<div class="empty"><div class="big">🎫</div>${t("noTickets")}</div>`}</div>
  </div>`;
  $("#ticketSearch").addEventListener("input", (e) => { filters.search = e.target.value; renderTickets(); const el = $("#ticketSearch"); el.focus(); el.setSelectionRange(el.value.length, el.value.length); });
  $("#filterStatus").addEventListener("change", (e) => { filters.status = e.target.value; renderTickets(); });
  $("#filterCategory").addEventListener("change", (e) => { filters.category = e.target.value; renderTickets(); });
  $("#filterPriority").addEventListener("change", (e) => { filters.priority = e.target.value; renderTickets(); });
}
function renderCreate() {
  $("#view-create").innerHTML = `<div class="form-grid">
    <form class="card" id="createForm">
      <div class="field"><label>${t("title")}</label><input id="ticketTitle" placeholder="${t("titlePh")}"></div>
      <div class="field"><label>${t("description")}</label><textarea id="ticketDesc" placeholder="${t("descPh")}"></textarea></div>
      <div class="two-fields">
        <div class="field"><label>${t("category")}</label><select id="ticketCategory">
          <option value="">${t("autoSmart")}</option>${CATEGORIES.map((c) => `<option value="${c}">${t(c)}</option>`).join("")}</select></div>
        <div class="field"><label>${t("priority")}</label><select id="ticketPriority">
          <option value="">${t("autoSmart")}</option>${PRIORITIES.map((p) => `<option value="${p}">${t(p)}</option>`).join("")}</select></div>
      </div>
      <div class="field"><label>${t("attachmentName")}</label><input id="ticketAttachment" placeholder="${t("attachmentPh")}"></div>
      <button class="primary" type="submit">${t("submitTicket")}</button>
    </form>
    <div class="card"><h3>✨ ${t("smartPanel")}</h3><p class="muted">${t("smartHint")}</p>
      <div class="suggestion" id="smartBox"></div>
      <h3 style="margin-top:20px">${t("suggestedSolutions")}</h3><p class="muted">${t("kbFirst")}</p>
      <div id="smartKb"></div>
    </div></div>`;
  const update = () => {
    const text = $("#ticketTitle").value + " " + $("#ticketDesc").value;
    const s = classify(text);
    $("#smartBox").innerHTML = text.trim() ? `
      <div class="bar-row"><span>${t("suggestedCategory")}</span><b>${t(s.category)}</b><span></span></div>
      <div class="bar-row"><span>${t("suggestedPriority")}</span><b>${t(s.priority)}</b><span></span></div>
      <span>${t("confidence")}: <b>${s.confidence}%</b></span>
      <div class="meter"><i style="width:${s.confidence}%"></i></div>
      <small class="muted">${t("matchedTerms")}: ${esc(s.matched.join(", ") || "-")}</small>`
      : `<p class="muted">${t("noneYet")}</p>`;
    $("#smartKb").innerHTML = text.trim() ? suggestKb(text).map(kbMini).join("") : "";
  };
  $("#ticketTitle").addEventListener("input", update);
  $("#ticketDesc").addEventListener("input", update);
  update();
  $("#createForm").addEventListener("submit", (e) => {
    e.preventDefault();
    const title = $("#ticketTitle").value.trim(), desc = $("#ticketDesc").value.trim();
    if (!title || !desc) { toast(t("fillRequired")); return; }
    const s = classify(title + " " + desc);
    const ticket = {
      id: state.nextTicketId++, reference: "HD-" + (2400 + state.nextTicketId),
      title, titleAr: title, description: desc, descriptionAr: desc,
      category: $("#ticketCategory").value || s.category,
      priority: $("#ticketPriority").value || s.priority,
      status: "new", requesterId: currentUser().id, assigneeId: null,
      createdAt: new Date().toISOString(), resolvedAt: null, rating: null, ratingComment: "",
      comments: [], attachments: []
    };
    const att = $("#ticketAttachment").value.trim();
    if (att) ticket.attachments.push({ filename: att, sizeBytes: 0, contentType: "metadata only" });
    state.tickets.unshift(ticket);
    state.users.filter((u) => u.role !== "customer").forEach((u) =>
      notify(u.id, "New ticket " + ticket.reference, "تذكرة جديدة " + ticket.reference, title, title));
    save(); toast(t("ticketCreated") + " · " + ticket.reference);
    state.view = "tickets"; renderAll(); openTicket(ticket.id);
  });
}
function kbMini(a) {
  const title = state.lang === "ar" ? a.titleAr : a.titleEn;
  const body = state.lang === "ar" ? a.bodyAr : a.bodyEn;
  return `<div class="comment"><b>${esc(title)}</b><p class="muted">${esc(body)}</p>
    <span class="badge">${t(a.category)}</span> <span class="badge green">👍 ${a.helpful}</span></div>`;
}
function renderKb() {
  let list = state.kb;
  if (kbSearch) {
    const q = kbSearch.toLowerCase();
    list = list.filter((a) => (a.titleEn + a.titleAr + a.bodyEn + a.bodyAr + a.tags + a.category).toLowerCase().includes(q));
  }
  $("#view-kb").innerHTML = `<div class="filters"><input id="kbSearchInput" type="search"
      placeholder="${t("kbSearch")}" value="${esc(kbSearch)}" style="min-width:min(520px,100%)"></div>
    <div class="kb-grid">${list.map((a) => `<article class="card kb-card">
      <span class="badge" style="align-self:flex-start">${t(a.category)}</span>
      <h3>${esc(state.lang === "ar" ? a.titleAr : a.titleEn)}</h3>
      <p>${esc(state.lang === "ar" ? a.bodyAr : a.bodyEn)}</p>
      <div><span class="badge green">👍 ${a.helpful} ${t("helpful")}</span>
      <button class="secondary" data-helpful="${a.id}">${t("markHelpful")}</button></div>
    </article>`).join("") || `<div class="card empty"><div class="big">📚</div>${t("noKb")}</div>`}</div>`;
  $("#kbSearchInput").addEventListener("input", (e) => {
    kbSearch = e.target.value; renderKb();
    const el = $("#kbSearchInput"); el.focus(); el.setSelectionRange(el.value.length, el.value.length);
  });
}
function renderAnalytics() {
  const a = analytics();
  const colors = ["#2563eb", "#7c3aed", "#06b6d4", "#16a34a", "#f59e0b", "#dc2626", "#64748b", "#ec4899"];
  let acc = 0;
  const segments = CATEGORIES.filter((c) => a.byCategory[c]).map((c, i) => {
    const start = acc; acc += 100 * a.byCategory[c] / Math.max(a.total, 1);
    return `${colors[i % colors.length]} ${start}% ${acc}%`;
  }).join(", ");
  $("#view-analytics").innerHTML = `
    <div class="grid kpis">
      ${[["🎫", a.total, t("totalTickets")], ["✅", a.resolved, t("resolved")],
         ["⏱", a.slaCompliance + "%", t("slaCompliance")], ["⭐", (a.avgRating ? a.avgRating.toFixed(1) : "-"), t("avgRating")]]
        .map((k) => `<div class="card kpi"><div><b>${k[1]}</b><span>${k[2]}</span></div><div class="icon">${k[0]}</div></div>`).join("")}
    </div>
    <div class="grid two">
      <div class="card"><h3>${t("categoryMix")}</h3><div class="donut-wrap">
        <div class="donut" style="background:conic-gradient(${segments || "#e5e7eb 0 100%"})"><b>${a.total}<small>${t("totalTickets")}</small></b></div>
        <div class="legend">${CATEGORIES.filter((c) => a.byCategory[c]).map((c, i) =>
          `<span><i style="background:${colors[i % colors.length]}"></i>${t(c)}: <b>${a.byCategory[c]}</b></span>`).join("")}</div>
      </div></div>
      <div class="card"><h3>${t("resultsTitle")}</h3><p class="muted">${t("resultsText")}</p>
        <p><span class="badge amber">${t("atRisk")}: ${a.atRisk}</span>
        <span class="badge red">${t("breached")}: ${a.breached}</span>
        <span class="badge green">${t("avgRating")}: ${a.avgRating ? a.avgRating.toFixed(1) : "-"} (${a.rated})</span></p>
        <h3>${t("agentWorkload")}</h3>
        ${a.workload.map((w) => `<div class="bar-row"><span>${esc(userName(w.user))}</span><span class="bar"><i style="width:${Math.min(100, w.count * 25)}%"></i></span><b>${w.count}</b></div>`).join("")}
      </div>
    </div>
    <div class="grid three">
      <div class="card"><h3>${t("byStatus")}</h3>${bars(a.byStatus, STATUSES, statusLabel)}</div>
      <div class="card"><h3>${t("byPriority")}</h3>${bars(a.byPriority, PRIORITIES, (k) => t(k))}</div>
      <div class="card"><h3>${t("byCategory")}</h3>${bars(a.byCategory, CATEGORIES, (k) => t(k))}</div>
    </div>`;
}
function renderNotifications() {
  const mine = state.notifications.filter((n) => n.userId === currentUser().id);
  $("#view-notifications").innerHTML = `<div class="card">
    <p><button class="secondary" id="markReadBtn">${t("markAllRead")}</button></p>
    ${mine.map((n) => `<div class="notification ${n.read ? "" : "unread"}"><div class="icon">🔔</div>
      <div><b>${esc(state.lang === "ar" ? n.titleAr : n.titleEn)}</b>
      <p class="muted" style="margin:4px 0">${esc(state.lang === "ar" ? n.bodyAr : n.bodyEn)}</p>
      <small class="muted">${fmtDate(n.createdAt)}</small></div></div>`).join("")
      || `<div class="empty"><div class="big">🔔</div>${t("noNotifications")}</div>`}
  </div>`;
  const btn = $("#markReadBtn");
  if (btn) btn.addEventListener("click", () => {
    state.notifications.forEach((n) => { if (n.userId === currentUser().id) n.read = true; });
    save(); renderAll(); toast(t("markedRead"));
  });
}
function openTicket(id) {
  selectedTicketId = id;
  const ticket = state.tickets.find((x) => x.id === id);
  if (!ticket) return;
  draftRating = ticket.rating || 0;
  const s = slaInfo(ticket);
  const agents = state.users.filter((u) => u.role !== "customer");
  const canManage = currentUser().role !== "customer";
  $("#ticketDrawer").innerHTML = `
    <div class="drawer-head"><div><span class="ref">${esc(ticket.reference)} · ${t("demoData")}</span>
      <h2 style="margin:6px 0">${esc(ticketTitle(ticket))}</h2>
      <div class="badges" style="justify-content:flex-start"><span class="badge">${statusLabel(ticket.status)}</span>
      <span class="badge gray">${t(ticket.category)}</span><span class="badge gray">${t(ticket.priority)}</span>${slaBadge(ticket)}</div></div>
      <button class="close-btn" id="closeDrawer" aria-label="${t("close")}">×</button></div>
    <p class="muted">${esc(ticketDesc(ticket))}</p>
    <div class="meta-grid">
      <div class="meta"><span>${t("requester")}</span><b>${esc(userName(userById(ticket.requesterId)))}</b></div>
      <div class="meta"><span>${t("assignee")}</span><b>${esc(userName(userById(ticket.assigneeId)))}</b></div>
      <div class="meta"><span>${t("created")}</span><b>${fmtDate(ticket.createdAt)}</b></div>
      <div class="meta"><span>${t("slaDeadline")}</span><b>${fmtDate(s.deadline.toISOString())}</b></div>
    </div>
    <div class="suggestion"><b>${t("workflow")}</b>
      <div class="meter"><i style="width:${Math.round(100 * (STATUSES.indexOf(ticket.status) + 1) / STATUSES.length)}%"></i></div>
      <small class="muted">${STATUSES.map(statusLabel).join(" ← ")}</small></div>
    ${canManage ? `<div class="two-fields" style="margin-top:16px">
      <div class="field"><label>${t("changeStatus")}</label><select id="drawerStatus">
        ${STATUSES.map((x) => `<option value="${x}" ${x === ticket.status ? "selected" : ""}>${statusLabel(x)}</option>`).join("")}</select></div>
      <div class="field"><label>${t("assignTo")}</label><select id="drawerAssignee">
        <option value="">${t("unassigned")}</option>
        ${agents.map((u) => `<option value="${u.id}" ${u.id === ticket.assigneeId ? "selected" : ""}>${esc(userName(u))}</option>`).join("")}</select></div>
    </div><button class="secondary" id="autoAssignBtn">${t("autoAssign")}</button>` : ""}
    <h3 style="margin-top:24px">${t("suggestedSolutions")}</h3>
    ${suggestKb(ticket.title + " " + ticket.description, 2).map(kbMini).join("")}
    <h3 style="margin-top:24px">${t("attachments")}</h3>
    ${ticket.attachments.length ? ticket.attachments.map((a) =>
      `<p>📎 <b>${esc(a.filename)}</b> <span class="muted">${a.sizeBytes ? Math.round(a.sizeBytes / 1024) + " KB" : ""} ${esc(a.contentType || "")}</span></p>`).join("")
      : `<p class="muted">-</p>`}
    <div class="filters"><input id="drawerAttachment" placeholder="${t("attachmentPh")}">
      <button class="secondary" id="addAttachmentBtn">${t("addAttachment")}</button></div>
    <h3 style="margin-top:24px">${t("comments")}</h3>
    <div>${ticket.comments.map((c) => `<div class="comment"><b>${esc(userName(userById(c.authorId)))}</b>
      <small> · ${fmtDate(c.createdAt)}</small><p style="margin:6px 0 0">${esc(state.lang === "ar" && c.bodyAr ? c.bodyAr : c.body)}</p></div>`).join("") || `<p class="muted">-</p>`}</div>
    <div class="field"><label>${t("addComment")}</label><textarea id="drawerComment" placeholder="${t("commentPh")}" style="min-height:90px"></textarea></div>
    <button class="primary" id="postCommentBtn">${t("postComment")}</button>
    <h3 style="margin-top:28px">${t("rateTitle")}</h3><p class="muted">${t("rateHint")}</p>
    <div class="stars" id="stars">${[1, 2, 3, 4, 5].map((n) =>
      `<button data-star="${n}" class="${n <= draftRating ? "on" : ""}" aria-label="${n}">★</button>`).join("")}</div>
    ${ticket.rating ? `<p><span class="badge green">${t("yourRating")}: ${ticket.rating} ★</span></p>` : ""}
    <button class="secondary" id="saveRatingBtn" ${(ticket.status === "resolved" || ticket.status === "closed") ? "" : "disabled"}>${t("saveRating")}</button>
    <p class="muted" style="margin-top:26px">Abdalmahmoud Adil Alnoor Suliman · عبدالمحمود عادل النور سليمان</p>`;
  $("#drawerBackdrop").classList.remove("hidden");
  $("#ticketDrawer").classList.remove("hidden");
  $("#closeDrawer").addEventListener("click", closeDrawer);
  const statusSel = $("#drawerStatus");
  if (statusSel) statusSel.addEventListener("change", () => {
    ticket.status = statusSel.value;
    ticket.resolvedAt = (ticket.status === "resolved" || ticket.status === "closed") ? new Date().toISOString() : null;
    notify(ticket.requesterId, "Ticket updated " + ticket.reference, "تم تحديث التذكرة " + ticket.reference,
      "Status: " + statusLabel(ticket.status), "الحالة: " + statusLabel(ticket.status));
    save(); renderAll(); openTicket(ticket.id); toast(t("statusUpdated"));
  });
  const assignSel = $("#drawerAssignee");
  if (assignSel) assignSel.addEventListener("change", () => {
    ticket.assigneeId = assignSel.value ? Number(assignSel.value) : null;
    if (ticket.assigneeId && ticket.status === "new") ticket.status = "open";
    notify(ticket.assigneeId, "Ticket assigned " + ticket.reference, "تم تعيين تذكرة لك " + ticket.reference, ticket.title, ticket.titleAr || ticket.title);
    save(); renderAll(); openTicket(ticket.id); toast(t("assigned"));
  });
  const autoBtn = $("#autoAssignBtn");
  if (autoBtn) autoBtn.addEventListener("click", () => {
    const loads = agents.map((u) => ({ u, n: state.tickets.filter((x) => x.assigneeId === u.id && x.status !== "resolved" && x.status !== "closed").length }));
    loads.sort((a, b) => a.n - b.n);
    ticket.assigneeId = loads[0].u.id;
    if (ticket.status === "new") ticket.status = "open";
    notify(ticket.assigneeId, "Ticket assigned " + ticket.reference, "تم تعيين تذكرة لك " + ticket.reference, ticket.title, ticket.titleAr || ticket.title);
    save(); renderAll(); openTicket(ticket.id); toast(t("assigned") + ": " + userName(loads[0].u));
  });
  $("#postCommentBtn").addEventListener("click", () => {
    const body = $("#drawerComment").value.trim();
    if (!body) return;
    ticket.comments.push({ id: Date.now(), authorId: currentUser().id, body, bodyAr: body, createdAt: new Date().toISOString() });
    const target = currentUser().id === ticket.requesterId ? ticket.assigneeId : ticket.requesterId;
    notify(target, "New comment " + ticket.reference, "تعليق جديد " + ticket.reference, body.slice(0, 120), body.slice(0, 120));
    save(); renderAll(); openTicket(ticket.id); toast(t("commentAdded"));
  });
  $("#addAttachmentBtn").addEventListener("click", () => {
    const name = $("#drawerAttachment").value.trim();
    if (!name) return;
    ticket.attachments.push({ filename: name, sizeBytes: 0, contentType: "metadata only" });
    save(); openTicket(ticket.id); toast(t("attachmentAdded"));
  });
  document.querySelectorAll("[data-star]").forEach((b) => b.addEventListener("click", () => {
    draftRating = Number(b.dataset.star);
    document.querySelectorAll("[data-star]").forEach((x) => x.classList.toggle("on", Number(x.dataset.star) <= draftRating));
  }));
  $("#saveRatingBtn").addEventListener("click", () => {
    if (!draftRating) return;
    ticket.rating = draftRating;
    save(); renderAll(); openTicket(ticket.id); toast(t("ratingSaved"));
  });
}
function closeDrawer() {
  selectedTicketId = null;
  $("#drawerBackdrop").classList.add("hidden");
  $("#ticketDrawer").classList.add("hidden");
}
function renderAll() {
  renderChrome();
  renderDashboard(); renderTickets(); renderCreate(); renderKb(); renderAnalytics(); renderNotifications();
  save();
}
document.addEventListener("click", (e) => {
  const viewBtn = e.target.closest("[data-view]");
  if (viewBtn) { state.view = viewBtn.dataset.view; closeDrawer(); renderAll(); window.scrollTo({ top: 0, behavior: "smooth" }); return; }
  const userBtn = e.target.closest("[data-switch-user]");
  if (userBtn) { state.currentUserId = Number(userBtn.dataset.switchUser); closeDrawer(); renderAll(); toast(t("switchedUser") + ": " + userName(currentUser())); return; }
  const ticketBtn = e.target.closest("[data-open-ticket]");
  if (ticketBtn) { openTicket(Number(ticketBtn.dataset.openTicket)); return; }
  const helpfulBtn = e.target.closest("[data-helpful]");
  if (helpfulBtn) {
    const article = state.kb.find((a) => a.id === Number(helpfulBtn.dataset.helpful));
    if (article) article.helpful += 1;
    save(); renderAll(); toast(t("helpfulSaved"));
  }
});
$("#langToggle").addEventListener("click", () => {
  state.lang = state.lang === "ar" ? "en" : "ar";
  renderAll();
  if (selectedTicketId) openTicket(selectedTicketId);
});
$("#themeToggle").addEventListener("click", () => {
  state.theme = state.theme === "dark" ? "light" : "dark"; renderAll();
});
$("#resetDemo").addEventListener("click", () => {
  const lang = state.lang, theme = state.theme;
  state = seedState(); state.lang = lang; state.theme = theme;
  filters = { status: "", category: "", priority: "", search: "" }; kbSearch = "";
  closeDrawer(); renderAll(); toast(t("demoReset"));
});
$("#newTicketBtn").addEventListener("click", () => { state.view = "create"; renderAll(); });
$("#bellBtn").addEventListener("click", () => { state.view = "notifications"; renderAll(); });
$("#drawerBackdrop").addEventListener("click", closeDrawer);
$("#globalSearch").addEventListener("input", (e) => {
  filters.search = e.target.value;
  if (state.view !== "tickets") state.view = "tickets";
  renderAll();
  const el = $("#globalSearch"); el.focus(); el.setSelectionRange(el.value.length, el.value.length);
});
document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeDrawer(); });
renderAll();
