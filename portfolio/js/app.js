/* ==========================================================================
   Portfolio app — language toggle + interactions
   ========================================================================== */

(function () {
  "use strict";

  // ---------- Translation dictionaries ----------
  const T = {
    en: {
      tagline: "LLM systems: retrieval, AI agents, and small-model research",
      stack: "Python · PyTorch · LLM · RAG · Computer Vision",
      contact1: "Heilbronn, Germany · +49 155 6351 7346 · harshil.gorasiya.0011@gmail.com",
      contact2: "LinkedIn: linkedin.com/in/harshil-gorasiya-054a58319 · GitHub: github.com/N0t-Harshil · Portfolio: harshil-0011.github.io/My-Portfolio",
      stampText: "VERIFIED",
      stampDate: "05.11.2026",
      seekingLabel: "Seeking:",
      seekingText: "Working student position (20 hrs/week during semester) · Full-time during semester breaks · Entry-level LLM/RAG role from 2027",
      availableLabel: "Available:",
      availableText: "immediately · ",
      residenceLabel: "Residence status:",
      residenceText: "valid residence permit with work permit",
      kpi1: "+8 pts", kpi1Label: "accuracy: 71% to 79%",
      kpi2: "–20%", kpi2Label: "training time (V100 GPUs)",
      kpi3: "2.4×", kpi3Label: "throughput vs. YOLOv5s",
      kpi4: "28–32 FPS", kpi4Label: "real-time object detection on CPU",
      kpi5: "8 providers", kpi5Label: "LLMs with failover (Ardan-CLI)",
      sectionProfile: "Profile",
      sectionEducation: "Education",
      sectionProjects: "Projects",
      sectionThesis: "Master's thesis · Ongoing",
      sectionMoreProjects: "More Projects",
      sectionExperience: "Professional Experience",
      sectionSkills: "Skills",
      sectionCertifications: "Certifications",
      sectionLanguages: "Languages",
      footerPostal: "Heilbronn, Germany",
      footerSources: "Sources",
      footerNoPhone: "No phone",

      // Profile
      profileText: "Master's student at Hochschule Heilbronn. I build LLM applications: local RAG systems with source citations, AI agents with tool use, and computer vision models that run on CPU. I also bring two ML internships, 10 months of AI-enabled web development, and a research project on reasoning modules for language models.",

      // Education
      edu1Date: "Since 03/2025",
      edu1Title: "M.Sc. Software Engineering and Management",
      edu1Org: "Hochschule Heilbronn",
      edu1Meta: "English-taught programme · GPA so far: 1.9 (German scale) · Expected graduation: 2027",
      edu2Date: "2020 – 2024",
      edu2Title: "B.Tech. Information Technology",
      edu2Org: "A. D. Patel Institute of Technology, Gujarat",
      edu2Meta: "India · Grade: 1.9 (converted to German scale)",

      // Projects (EN titles)
      p1Kind: "AI Agent",
      p1Title: "Ardan-CLI: AI Coding Agent for the Terminal",
      p1Stack: "TypeScript, Node.js, MCP, LSP",
      p1Item1: "Agent with streaming, plan mode, sub-agents and checkpoints; <strong>35 tools</strong>.",
      p1Item2: "<strong>8 LLM providers</strong> with automatic failover; <strong>0 runtime dependencies</strong>, MCP and LSP client implemented from scratch.",
      p1Item3: "<strong>8.1 ms</strong> overhead per agent step (excluding model time); automated tests on Linux, macOS and Windows.",
      p2Kind: "Research Engine",
      p2Title: "Local Perplex: local AI research assistant with source citations",
      p2Stack: "Python, FastAPI, SSE, SQLite, Ollama, Docker",
      p2Item1: "Searches the web and your own documents (PDF, Word, Excel) and streams answers with citations.",
      p2Item2: "<strong>26 LLM providers</strong>, 7 search backends, fully offline when desired.",
      p2Item3: "<strong>17× better hit quality</strong> than my first version (BEIR SciFact); answer page in about <strong>200 ms</strong>; knowledge graph with <strong>77×</strong> faster writes.",
      p3Kind: "RAG System",
      p3Title: "ANVITHA: local knowledge base with cited answers",
      p3Stack: "Python, FastAPI, Ollama, SQLite, BM25",
      p3Item1: "Turns PDF, text and Markdown files into a networked knowledge base; every answer names the page of the original source.",
      p3Item2: "Every sentence of the answer is checked against the sources; unsupported statements are removed.",
      p3Item3: "Off-topic questions are rejected in under <strong>0.3 s</strong>, without a model call.",
      p3Item4: "Notes as editable Markdown with a full change log; runs entirely local via Ollama.",

      // Thesis
      thesisDate: "Research",
      thesisTitle: "Ekdant: Reasoning Module for Language Models",
      thesisOrg: "Hochschule Heilbronn, supervised by a professor",
      thesisMeta: "PyTorch, Hugging Face",
      thesisItem1: "Parallel debate module (4 paths, consensus) added as a final stage to SmolLM2-135M; <strong>+19.6M parameters</strong>.",
      thesisItem2: "Controlled comparison against an architecture-matched baseline on medical question answering: the best variant leads on every metric, by a narrow margin.",
      thesisItem3: "Literature base of 66 research papers.",

      // More projects
      mp1Date: "BHOLE · released 23 Dec 2026",
      mp1Title: "BHOLE: tiny speech models built from scratch",
      mp1Meta: "Python, PyTorch, ONNX · 5M-parameter text-to-speech and 10M-parameter speech-to-text, trained on one laptop; TTS runs up to 49× real time on CPU.",
      mp2Date: "Ardan-CLI",
      mp2Title: "Terminal coding agent with multi-provider failover",
      mp2Meta: "TypeScript, Node.js, MCP, LSP · 35 tools, 8 LLM providers with automatic failover, and 8.1 ms agent-step overhead.",

      // Experience
      exp1Date: "05/2024 – 02/2025",
      exp1Title: "AI & Web Solutions Developer",
      exp1Org: "Aani Brothers Infotech, Surat, India · 10 months",
      exp1Item1: "Built web applications that turn business requirements into user interfaces and workflows, including AI-enabled features.",
      exp1Item2: "Conducted user research, wireframing, and prototyping; optimized designs for usability.",
      exp2Date: "12/2023 – 04/2024",
      exp2Title: "Deep Learning Intern",
      exp2Org: "PD Avenue, Surat, India · 5 months",
      exp2Item1: "Built a residual-block CNN (TensorFlow/Keras) for age and gender classification on <strong>22,000+ images</strong>; raised accuracy from <strong>71% to 79%</strong>.",
      exp2Item2: "Cut training time on V100 GPUs by <strong>20%</strong> (learning-rate scheduling, larger batch size) with no loss of accuracy.",
      exp2Item3: "Identified and fixed a data-leakage issue.",
      exp3Date: "05/2023 – 06/2023",
      exp3Title: "Machine Learning Intern",
      exp3Org: "Dotcom IoT LLP, Surat, India · 2 months",
      exp3Item1: "YOLOv8n object detection on a CPU-only edge device (Intel Core i7): 720p video at <strong>28–32 FPS</strong>; <strong>2.4× higher throughput</strong> than YOLOv5s.",
      exp3Item2: "Curated and annotated <strong>3,000+ images</strong> across five vehicle classes.",
      exp3Item3: "Reduced false positives in low light by <strong>18%</strong> through IoU and NMS tuning.",

      // Skills
      skillProg: "Programming",
      skillProgVal: "Python, TypeScript, Node.js, SQL, Bash",
      skillEng: "Engineering",
      skillEngVal: "Git, GitHub Actions (CI/CD), Docker, Linux, pytest, REST APIs, FastAPI, Flask, streaming (SSE), JSON-RPC",
      skillML: "ML & Vision",
      skillMLVal: "PyTorch, TensorFlow/Keras, Hugging Face Transformers, YOLOv8, CNNs with residual blocks, object detection, super-resolution (Real-ESRGAN), OpenCV, data annotation, hyperparameter tuning, learning-rate scheduling, overfitting analysis",
      skillLLM: "LLM & Agents",
      skillLLMVal: "RAG systems, retrieval (BM25, embeddings), knowledge graphs, source-grounded answering, prompt engineering, fine-tuning, small language models (SmolLM2), AI agents with tool use (ReAct), Model Context Protocol (MCP), Anthropic API, OpenAI-compatible APIs, Ollama",
      skillEval: "Evaluation & Research",
      skillEvalVal: "A/B experiment design, model evaluation (accuracy, latency, throughput, PSNR/SSIM, perplexity, ROUGE-L), literature review",
      skillDb: "Databases & UX",
      skillDbVal: "SQLite, PostgreSQL, MongoDB, NumPy · user research, wireframing, prototyping, usability",

      // Certifications
      cert2026: "2026",
      cert2026Val: "Claude with the Anthropic API · Model Context Protocol: Advanced Topics (both Anthropic)",
      cert2025: "2025",
      cert2025Val: "Machine Learning with Python (IBM) · Fundamentals of Data Science (Databricks)",

      // Languages
      langVal: "<strong>English:</strong> fluent · <strong>German:</strong> A2–B1 · <strong>Hindi:</strong> fluent · <strong>Gujarati:</strong> native",

      // Project section kind labels (EN)
      kindProject: "§ project",
    },
    de: {
      tagline: "LLM-Systeme: Retrieval, KI-Agenten und Forschung zu kleinen Modellen",
      stack: "Python · PyTorch · LLM · RAG · Computer Vision",
      contact1: "Heilbronn, Deutschland · +49 155 6351 7346 · harshil.gorasiya.0011@gmail.com",
      contact2: "LinkedIn: linkedin.com/in/harshil-gorasiya-054a58319 · GitHub: github.com/N0t-Harshil · Portfolio: harshil-0011.github.io/My-Portfolio",
      stampText: "GEPRÜFT",
      stampDate: "05.11.2026",
      seekingLabel: "Gesucht:",
      seekingText: "Werkstudentenstelle (20 Std./Woche im Semester) · Vollzeit in den Semesterferien · Berufseinstieg ab 2027",
      availableLabel: "Verfügbar:",
      availableText: "ab sofort · ",
      residenceLabel: "Aufenthaltstitel:",
      residenceText: "gültige Aufenthaltserlaubnis mit Arbeitserlaubnis",
      kpi1: "+8 Pkt.", kpi1Label: "Genauigkeit: 71 % auf 79 %",
      kpi2: "–20 %", kpi2Label: "Trainingszeit (V100-GPUs)",
      kpi3: "2,4×", kpi3Label: "Durchsatz gegenüber YOLOv5s",
      kpi4: "28–32 FPS", kpi4Label: "Echtzeit-Objekterkennung auf CPU",
      kpi5: "8 Anbieter", kpi5Label: "LLMs mit Failover (Ardan-CLI)",
      sectionProfile: "Kurzprofil",
      sectionEducation: "Studium",
      sectionProjects: "Projekte",
      sectionThesis: "Masterarbeit · Laufend",
      sectionMoreProjects: "Weitere Projekte",
      sectionExperience: "Berufserfahrung",
      sectionSkills: "Kenntnisse",
      sectionCertifications: "Zertifikate",
      sectionLanguages: "Sprachen",
      footerPostal: "Heilbronn, Deutschland",
      footerSources: "Quellen",
      footerNoPhone: "Kein Telefon",

      profileText: "Masterstudent an der Hochschule Heilbronn. Ich baue LLM-Anwendungen: lokale RAG-Systeme mit Quellenangaben, KI-Agenten mit Tool-Nutzung und Computer-Vision-Modelle für den Einsatz auf CPU. Dazu zwei ML-Praktika, 10 Monate Webentwicklung mit KI-Funktionen und ein Forschungsprojekt zu Reasoning-Modulen für Sprachmodelle.",

      edu1Date: "Seit 03/2025",
      edu1Title: "M.Sc. Software Engineering and Management",
      edu1Org: "Hochschule Heilbronn",
      edu1Meta: "Englischsprachiger Studiengang · Notendurchschnitt bisher: 1,9 · Voraussichtlicher Abschluss: 2027",
      edu2Date: "2020 – 2024",
      edu2Title: "B.Tech. Information Technology",
      edu2Org: "A. D. Patel Institute of Technology, Gujarat",
      edu2Meta: "Indien · Note: 1,9 (umgerechnet auf deutsche Skala)",

      p1Kind: "KI-Agent",
      p1Title: "Ardan-CLI: KI-Coding-Agent für das Terminal",
      p1Stack: "TypeScript, Node.js, MCP, LSP",
      p1Item1: "Agent mit Streaming, Plan-Modus, Sub-Agenten und Checkpoints; <strong>35 Werkzeuge</strong>.",
      p1Item2: "<strong>8 LLM-Anbieter</strong> mit automatischem Failover; <strong>0 Laufzeit-Abhängigkeiten</strong>, MCP- und LSP-Client selbst implementiert.",
      p1Item3: "<strong>8,1 ms</strong> Overhead pro Agent-Schritt (ohne Modellzeit); automatisierte Tests auf Linux, macOS und Windows.",
      p2Kind: "Recherche-Engine",
      p2Title: "Local Perplex: lokaler KI-Recherche-Assistent mit Quellenbelegen",
      p2Stack: "Python, FastAPI, SSE, SQLite, Ollama, Docker",
      p2Item1: "Durchsucht Web und eigene Dokumente (PDF, Word, Excel) und streamt Antworten mit Zitaten.",
      p2Item2: "<strong>26 LLM-Anbieter</strong>, 7 Suchbackends, auf Wunsch vollständig offline betreibbar.",
      p2Item3: "<strong>17× bessere Trefferqualität</strong> als meine erste Version (BEIR SciFact); Antwortseite in ca. <strong>200 ms</strong>; Wissensgraph mit <strong>77×</strong> schnelleren Schreibvorgängen.",
      p3Kind: "RAG-System",
      p3Title: "ANVITHA: lokale Wissensdatenbank mit belegten Antworten",
      p3Stack: "Python, FastAPI, Ollama, SQLite, BM25",
      p3Item1: "Macht PDF-, Text- und Markdown-Dateien zu einer vernetzten Wissensdatenbank; jede Antwort nennt die Seite der Originalquelle.",
      p3Item2: "Jeder Satz der Antwort wird gegen die Quellen geprüft; nicht belegte Aussagen werden entfernt.",
      p3Item3: "Fragen außerhalb des Themas werden in unter <strong>0,3 s</strong> abgelehnt, ohne Modellaufruf.",
      p3Item4: "Notizen als editierbares Markdown mit vollständigem Änderungsprotokoll; läuft vollständig lokal über Ollama.",

      thesisDate: "Forschung",
      thesisTitle: "Ekdant: Reasoning-Modul für Sprachmodelle",
      thesisOrg: "Hochschule Heilbronn, betreut durch einen Professor",
      thesisMeta: "PyTorch, Hugging Face",
      thesisItem1: "Paralleles Debattenmodul (4 Pfade, Konsens) als zusätzliche Stufe auf SmolLM2-135M; <strong>+19,6 Mio. Parameter</strong>.",
      thesisItem2: "Kontrollierter Vergleich mit gleich aufgebauter Baseline auf medizinischer Frage-Antwort-Aufgabe: bestes Modell in allen Metriken vorn, mit knappem Abstand.",
      thesisItem3: "Literaturbasis mit 66 Fachartikeln.",

      mp1Date: "BHOLE · veröffentlicht am 23. Dez. 2026",
      mp1Title: "BHOLE: kleine Sprachmodelle von Grund auf entwickelt",
      mp1Meta: "Python, PyTorch, ONNX · Text-zu-Sprache mit 5 Mio. und Sprache-zu-Text mit 10 Mio. Parametern, auf einem Laptop trainiert; TTS läuft auf der CPU bis zu 49× Echtzeit.",
      mp2Date: "Ardan-CLI",
      mp2Title: "Terminal-Coding-Agent mit mehreren LLM-Anbietern",
      mp2Meta: "TypeScript, Node.js, MCP, LSP · 35 Werkzeuge, 8 LLM-Anbieter mit automatischem Failover und 8,1 ms Overhead pro Agent-Schritt.",

      exp1Date: "05/2024 – 02/2025",
      exp1Title: "AI & Web Solutions Developer",
      exp1Org: "Aani Brothers Infotech, Surat, Indien · 10 Monate",
      exp1Item1: "Entwicklung webbasierter Anwendungen: Geschäftsanforderungen in Benutzeroberflächen und Abläufe übersetzt, auch mit KI-Funktionen.",
      exp1Item2: "Nutzerforschung, Wireframing und Prototyping; Designs für bessere Usability optimiert.",
      exp2Date: "12/2023 – 04/2024",
      exp2Title: "Deep Learning Intern",
      exp2Org: "PD Avenue, Surat, Indien · 5 Monate",
      exp2Item1: "CNN mit Residual-Blöcken (TensorFlow/Keras) für Alters- und Geschlechtsklassifikation auf <strong>22.000+ Bildern</strong>; Genauigkeit von <strong>71 % auf 79 %</strong> gesteigert.",
      exp2Item2: "Trainingszeit auf V100-GPUs um <strong>20 %</strong> gesenkt (Learning-Rate-Scheduling, größere Batchgröße), ohne Genauigkeitsverlust.",
      exp2Item3: "Data-Leakage erkannt und behoben.",
      exp3Date: "05/2023 – 06/2023",
      exp3Title: "Machine Learning Intern",
      exp3Org: "Dotcom IoT LLP, Surat, Indien · 2 Monate",
      exp3Item1: "YOLOv8n-Objekterkennung auf CPU-Edge-Gerät (Intel Core i7): 720p-Video mit <strong>28–32 FPS</strong>; <strong>2,4× höherer Durchsatz</strong> als YOLOv5s.",
      exp3Item2: "<strong>3.000+ Bilder</strong> für fünf Fahrzeugklassen annotiert.",
      exp3Item3: "Falsch-Positive bei schwachem Licht durch IoU- und NMS-Anpassung um <strong>18 %</strong> reduziert.",

      skillProg: "Programmierung",
      skillProgVal: "Python, TypeScript, Node.js, SQL, Bash",
      skillEng: "Engineering",
      skillEngVal: "Git, GitHub Actions (CI/CD), Docker, Linux, pytest, REST-APIs, FastAPI, Flask, Streaming (SSE), JSON-RPC",
      skillML: "ML & Vision",
      skillMLVal: "PyTorch, TensorFlow/Keras, Hugging Face Transformers, YOLOv8, CNNs mit Residual-Blöcken, Objekterkennung, Super-Resolution (Real-ESRGAN), OpenCV, Datenannotation, Hyperparameter-Tuning, Learning-Rate-Scheduling, Overfitting-Analyse",
      skillLLM: "LLM & Agenten",
      skillLLMVal: "RAG-Systeme, Retrieval (BM25, Embeddings), Wissensgraphen, Quellenprüfung für Antworten, Prompt Engineering, Fine-Tuning, kleine Sprachmodelle (SmolLM2), KI-Agenten mit Tool-Nutzung (ReAct), Model Context Protocol (MCP), Anthropic API, OpenAI-kompatible APIs, Ollama",
      skillEval: "Evaluation & Forschung",
      skillEvalVal: "A/B-Experimentdesign, Modellbewertung (Genauigkeit, Latenz, Durchsatz, PSNR/SSIM, Perplexität, ROUGE-L), Literaturrecherche",
      skillDb: "Datenbanken & UX",
      skillDbVal: "SQLite, PostgreSQL, MongoDB, NumPy · Nutzerforschung, Wireframing, Prototyping, Usability",

      cert2026: "2026",
      cert2026Val: "Claude with the Anthropic API · Model Context Protocol: Advanced Topics (beide Anthropic)",
      cert2025: "2025",
      cert2025Val: "Machine Learning with Python (IBM) · Fundamentals of Data Science (Databricks)",

      langVal: "<strong>Englisch:</strong> fließend · <strong>Deutsch:</strong> A2–B1 · <strong>Hindi:</strong> fließend · <strong>Gujarati:</strong> Muttersprache",

      kindProject: "§ projekt",
    },
  };

  // ---------- Helpers ----------
  function $el(id) {
    return document.getElementById(id);
  }

  function setText(id, key, lang) {
    const el = $el(id);
    const dict = T[lang];
    if (!el || !dict || dict[key] === undefined) return;
    if (key.indexOf("Item") !== -1 || key.indexOf("Val") !== -1 || key.indexOf("Meta") !== -1 || key.indexOf("Text") !== -1 || key.indexOf("Org") !== -1) {
      el.innerHTML = dict[key];
    } else {
      el.textContent = dict[key];
    }
  }

  // ---------- Language state ----------
  let currentLang = "en";

  function applyLang(lang) {
    currentLang = lang;
    document.documentElement.lang = lang;

    // Header
    setText("tagline", "tagline", lang);
    setText("stack", "stack", lang);
    setText("contact-line-1", "contact1", lang);
    setText("contact-line-2", "contact2", lang);
    setText("stamp-text", "stampText", lang);
    setText("stamp-date", "stampDate", lang);

    // Seeking bar
    setText("seeking-label", "seekingLabel", lang);
    setText("seeking-text", "seekingText", lang);
    setText("available-label", "availableLabel", lang);
    setText("available-text", "availableText", lang);
    setText("residence-label", "residenceLabel", lang);
    setText("residence-text", "residenceText", lang);

    // KPI
    setText("kpi-1", "kpi1", lang);
    setText("kpi-1-label", "kpi1Label", lang);
    setText("kpi-2", "kpi2", lang);
    setText("kpi-2-label", "kpi2Label", lang);
    setText("kpi-3", "kpi3", lang);
    setText("kpi-3-label", "kpi3Label", lang);
    setText("kpi-4", "kpi4", lang);
    setText("kpi-4-label", "kpi4Label", lang);
    setText("kpi-5", "kpi5", lang);
    setText("kpi-5-label", "kpi5Label", lang);

    // Sections
    setText("section-profile", "sectionProfile", lang);
    setText("section-education", "sectionEducation", lang);
    setText("section-projects", "sectionProjects", lang);
    setText("section-thesis", "sectionThesis", lang);
    setText("section-more-projects", "sectionMoreProjects", lang);
    setText("section-experience", "sectionExperience", lang);
    setText("section-skills", "sectionSkills", lang);
    setText("section-certifications", "sectionCertifications", lang);
    setText("section-languages", "sectionLanguages", lang);

    // Profile
    setText("profile-text", "profileText", lang);

    // Education
    setText("edu-1-date", "edu1Date", lang);
    setText("edu-1-title", "edu1Title", lang);
    setText("edu-1-org", "edu1Org", lang);
    setText("edu-1-meta", "edu1Meta", lang);
    setText("edu-2-date", "edu2Date", lang);
    setText("edu-2-title", "edu2Title", lang);
    setText("edu-2-org", "edu2Org", lang);
    setText("edu-2-meta", "edu2Meta", lang);

    // Projects
    setText("p1-kind", "p1Kind", lang);
    setText("p1-title", "p1Title", lang);
    setText("p1-stack", "p1Stack", lang);
    setText("p1-item-1", "p1Item1", lang);
    setText("p1-item-2", "p1Item2", lang);
    setText("p1-item-3", "p1Item3", lang);
    setText("p2-kind", "p2Kind", lang);
    setText("p2-title", "p2Title", lang);
    setText("p2-stack", "p2Stack", lang);
    setText("p2-item-1", "p2Item1", lang);
    setText("p2-item-2", "p2Item2", lang);
    setText("p2-item-3", "p2Item3", lang);
    setText("p3-kind", "p3Kind", lang);
    setText("p3-title", "p3Title", lang);
    setText("p3-stack", "p3Stack", lang);
    setText("p3-item-1", "p3Item1", lang);
    setText("p3-item-2", "p3Item2", lang);
    setText("p3-item-3", "p3Item3", lang);
    setText("p3-item-4", "p3Item4", lang);

    // Thesis
    setText("thesis-date", "thesisDate", lang);
    setText("thesis-title", "thesisTitle", lang);
    setText("thesis-org", "thesisOrg", lang);
    setText("thesis-meta", "thesisMeta", lang);
    setText("thesis-item-1", "thesisItem1", lang);
    setText("thesis-item-2", "thesisItem2", lang);
    setText("thesis-item-3", "thesisItem3", lang);

    // More projects
    setText("mp-1-date", "mp1Date", lang);
    setText("mp-1-title", "mp1Title", lang);
    setText("mp-1-meta", "mp1Meta", lang);
    setText("mp-2-date", "mp2Date", lang);
    setText("mp-2-title", "mp2Title", lang);
    setText("mp-2-meta", "mp2Meta", lang);

    // Experience
    setText("exp-1-date", "exp1Date", lang);
    setText("exp-1-title", "exp1Title", lang);
    setText("exp-1-org", "exp1Org", lang);
    setText("exp-1-item-1", "exp1Item1", lang);
    setText("exp-1-item-2", "exp1Item2", lang);
    setText("exp-2-date", "exp2Date", lang);
    setText("exp-2-title", "exp2Title", lang);
    setText("exp-2-org", "exp2Org", lang);
    setText("exp-2-item-1", "exp2Item1", lang);
    setText("exp-2-item-2", "exp2Item2", lang);
    setText("exp-2-item-3", "exp2Item3", lang);
    setText("exp-3-date", "exp3Date", lang);
    setText("exp-3-title", "exp3Title", lang);
    setText("exp-3-org", "exp3Org", lang);
    setText("exp-3-item-1", "exp3Item1", lang);
    setText("exp-3-item-2", "exp3Item2", lang);
    setText("exp-3-item-3", "exp3Item3", lang);

    // Skills (dynamic grid - handle separately below)

    // Certifications
    setText("cert2026", "cert2026", lang);
    // cert2026Val etc handled in skills section

    // Languages
    // langVal handled separately

    // Footer
    setText("footer-postal", "footerPostal", lang);
    setText("footer-sources", "footerSources", lang);
    setText("footer-nophone", "footerNoPhone", lang);

    // Re-render dynamic grids
    renderSkills(lang);
    renderCerts(lang);
    renderLangs(lang);

    document.title = lang === "en"
      ? "Harshil Gorasiya — LLM & RAG Engineer"
      : "Harshil Gorasiya — LLM & RAG Engineer";
  }

  // ---------- Dynamic grids ----------
  function renderSkills(lang) {
    const d = T[lang];
    const rows = [
      { dateId: "skill-prog-date", valId: "skill-prog-val", dateKey: "skillProg", valKey: "skillProgVal" },
      { dateId: "skill-eng-date", valId: "skill-eng-val", dateKey: "skillEng", valKey: "skillEngVal" },
      { dateId: "skill-ml-date", valId: "skill-ml-val", dateKey: "skillML", valKey: "skillMLVal" },
      { dateId: "skill-llm-date", valId: "skill-llm-val", dateKey: "skillLLM", valKey: "skillLLMVal" },
      { dateId: "skill-eval-date", valId: "skill-eval-val", dateKey: "skillEval", valKey: "skillEvalVal" },
      { dateId: "skill-db-date", valId: "skill-db-val", dateKey: "skillDb", valKey: "skillDbVal" },
    ];
    rows.forEach(({ dateId, valId, dateKey, valKey }) => {
      const de = $el(dateId);
      const ve = $el(valId);
      if (de) de.textContent = d[dateKey];
      if (ve) ve.innerHTML = d[valKey];
    });
  }

  function renderCerts(lang) {
    const d = T[lang];
    // cert rows
    const c1Date = $el("cert-2026-date");
    const c1Val = $el("cert-2026-val");
    const c2Date = $el("cert-2025-date");
    const c2Val = $el("cert-2025-val");
    if (c1Date) c1Date.textContent = d.cert2026;
    if (c1Val) c1Val.innerHTML = d.cert2026Val;
    if (c2Date) c2Date.textContent = d.cert2025;
    if (c2Val) c2Val.innerHTML = d.cert2025Val;
  }

  function renderLangs(lang) {
    const d = T[lang];
    const lv = $el("lang-val");
    if (lv) lv.innerHTML = d.langVal;
  }

  // ---------- Init ----------
  function init() {
    // Detect language from hash or default
    const hash = window.location.hash.replace("#", "");
    if (hash === "cv-de" || hash === "de") {
      applyLang("de");
    } else {
      applyLang("en");
    }

    // Hash change listener
    window.addEventListener("hashchange", () => {
      const h = window.location.hash.replace("#", "");
      if (h === "cv-de" || h === "de") applyLang("de");
      else if (h === "cv-en" || h === "en") applyLang("en");
    });
  }

  document.addEventListener("DOMContentLoaded", init);
})();
