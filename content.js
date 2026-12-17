// Single source of truth for resume copy, shared by v1, v3 and v4.
// Markup: **strong**, [[hyperlink]] (v1/v3 reuse the template paragraph's links in
// order; a [[link]] beyond those gets a new one from `links` below).

const C = {
  name: 'Parvez Ahmed',
  // Kept short so it sits on one line in every layout (v3's header runs ~20pt).
  // The framework keywords live in Profile and Skills, so ATS coverage is intact.
  title: 'Senior Software Engineer | Frontend',

  contact: {
    email: 'amdpvz@gmail.com',
    phone: '+91 97065 19278',
    location: 'Bengaluru, Karnataka',
    linkedin: 'linkedin.com/in/amdpvz',
    github: 'github.com/pvzamd',
    // Shown as a word, not the URL: the Cloudflare subdomain ("-nud") reads oddly.
    website: 'Notebook',
  },

  // hyperlink targets, reused from the existing versions
  links: {
    'linkedin.com/in/amdpvz': 'https://www.linkedin.com/in/amdpvz/',
    'github.com/pvzamd': 'https://github.com/pvzamd',
    'Notebook': 'https://parvez-ahmed-nud.pages.dev/',
    'amdpvz@gmail.com': 'mailto:amdpvz@gmail.com',
    'Alice Blue Financial Services': 'https://aliceblueonline.com/',
    'Rise': 'https://rise.aliceblueonline.com/',
    'Corporate Website': 'https://aliceblueonline.com/',
    'TradeSchool': 'https://tradeschool.aliceblueonline.com/',
    'Software AG': 'https://www.softwareag.com/en/',
    'CrowInfo': 'https://www.crowinfo.com/',
    'Learnings': 'https://learnings-3e7.pages.dev/',
    'certificate': 'https://learnings-3e7.pages.dev/nism-vii/certificate/',
    'Dual-Hangman Game': 'https://github.com/pvzamd/dual-hangman',
  },

  profile:
    'Senior Software Engineer with 5+ years building fintech and enterprise web products in Vue 3, React and Next.js, with Node.js backends. ' +
    "Top contributor to Alice Blue's Rise mutual-fund platform; now lead the company's Next.js website and TradeSchool, owning architecture, code review and releases. " +
    'Driven by measurable results: faster pages, stronger SEO, fewer production surprises.',

  jobs: [
    {
      company: 'Alice Blue Financial Services',
      role: 'Senior Software Engineer',
      dates: 'Feb 2025 – Present',
      suffix: '',
      bullets: [
        // slot with 1 hyperlink (Rise)
        "Built [[Rise]], Alice Blue's **Vue 3** mutual-fund platform, from scratch as its largest code contributor (~43% of the code): IPO, goal-investing and ELSS flows, payments on **BSE StarMF 2.0**, and a shared API service layer.",
        // slot with 2 hyperlinks (Corporate Website, TradeSchool)
        'Lead the [[Corporate Website]] and [[TradeSchool]] in **Next.js**: architecture, code review (~400 PRs merged), production releases and mentoring.',
        'Redesigned and launched TradeSchool in **Next.js 16** and **Tailwind 4**; built **Razorpay** checkout and designed its **MySQL** auth backend.',
        'Built SEO-first stock and IPO sections (**7,000+** pages with TradingView charts); cut Google-reported 404s by **92%** (34.5k to 2.7k) via nginx redirects and sitemaps.',
        'Improved INP: removed Material UI, deferred third-party tags (main-thread busy **343 to 18 ms/s**), built real-user INP attribution, and cut a brokerage-calculator tap from **~4 s to under 0.2 s**.',
        'Traced a silent 4-day lead-API outage (1,115 failed submissions behind HTTP 200s); moved CRM leads to **Next.js** routes that log every submission in **MySQL**.',
        'Designed and shipped the internal Performance Management System solo (**Next.js**, **Prisma/MySQL**, **AWS EC2**), automating monthly reviews, weighted scoring and email notifications for 83 employees.',
        'Shipped an embeddable **Vue 3** support-chat library for the vendor-maintained ANT trading app (9 languages, 170 test assertions), a **Node.js** LeadSquared CRM sync job, and Outlook-safe email templates on **AWS S3**.',
      ],
    },
    {
      company: 'Software AG',
      role: 'Software Engineer',
      dates: 'Feb 2022 – Apr 2024',
      suffix: '',
      bullets: [
        'Built most of the card-based bots in a 50+ **Webex** bot catalogue on **webMethods**, with up to 20 actions each and **Adaptive Cards**.',
        'Refactored legacy **webMethods** code to **ES6+**, cutting workflow time by **40%**, webhook startup by **75%** and API transaction costs by **15%**.',
        'Built per-bot usage and error reports for Cisco from **MongoDB** logs in **Node.js**.',
        'Helped migrate **AppHub** from class-based to functional **React** components.',
      ],
    },
    {
      company: 'CrowInfo',
      role: 'Web Developer (Internship)',
      dates: 'Feb 2021 – Feb 2022',
      suffix: '',
      bullets: [
        'Built client web apps in e-commerce, automotive, education and logistics using **HTML**, **CSS**, **JavaScript** and **Vue.js**.',
      ],
    },
  ],

  projects: [
    '[[Learnings]]: NISM exam-prep site in plain **JavaScript** (notes, 349 questions, mock exam) on **Cloudflare Pages**, shared with colleagues; built with Claude Code. Used it to pass **NISM Series VII** (77.5%, [[certificate]]).',
    '[[Dual-Hangman Game]]: Real-time two-player game in **TypeScript** (**React**, **Node.js**, **Socket.IO**), hosted on **AWS EC2** with NGINX and PM2; built with AI-assisted development (Claude Code, Antigravity IDE).',
  ],

  // label / value pairs — 9 rows, matching the slots available in v1's sidebar
  skills: [
    ['Frontend', 'Vue.js 3 (Composition API), React, Next.js (App Router), Pinia, TradingView'],
    ['Languages', 'JavaScript (ES6+), TypeScript'],
    ['Backend', 'Node.js, Express, Prisma ORM, cron jobs'],
    ['Integration', 'REST APIs, OAuth, Webhooks, WordPress, LeadSquared'],
    ['Databases', 'MySQL, MongoDB'],
    ['UI & Styling', 'HTML5, CSS3, Tailwind CSS, SASS/SCSS, Material UI, Vuetify, Bootstrap'],
    ['Cloud & DevOps', 'AWS EC2/S3, NGINX, PM2, Docker, GitHub Actions'],
    ['Testing & Tools', 'Vitest, Git, GitHub, Postman, Figma'],
    ['Practices', 'Technical SEO, Core Web Vitals, a11y, Code review, Mentoring'],
  ],

  education: [
    {
      degree: 'Master of Computer Application (MCA)',
      short: 'Master of Computer Application',
      school: 'Tezpur University, Assam',
      years: '2018 – 2021',
      score: 'CGPA 8.04',
    },
    {
      degree: 'Bachelor of Computer Application (BCA)',
      short: 'Bachelor of Computer Application',
      school: 'Gauhati University, Assam',
      years: '2015 – 2018',
      score: 'CGPA 7.3',
    },
    {
      degree: 'Diploma in Civil Engineering',
      short: 'Diploma in Civil Engineering',
      school: 'Assam Engineering Institute, Assam',
      years: '2010 – 2014',
      score: '66.46%',
    },
  ],
};

module.exports = C;
