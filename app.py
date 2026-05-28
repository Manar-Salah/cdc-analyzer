import streamlit as st
import os
import time
import shutil
from datetime import datetime
from rag_pipeline import (
    load_documents,
    split_documents,
    create_vectorstore,
    load_vectorstore,
    create_rag_chain
)

#configuration principale de l'interface
st.set_page_config(
    page_title="CDC Analyzer",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    * { font-family: 'Inter', sans-serif; }
    .main { background-color: #f0f4f8; }

    .hero {
        background: linear-gradient(135deg, #0f2447 0%, #1565c0 50%, #1e88e5 100%);
        padding: 3rem 2rem; border-radius: 20px; color: white;
        text-align: center; margin-bottom: 2rem;
        box-shadow: 0 8px 32px rgba(21,101,192,0.3);
        position: relative; overflow: hidden;
    }
    .hero canvas { position: absolute; top:0; left:0; width:100%; height:100%; pointer-events:none; }
    .hero-content { position: relative; z-index: 2; }
    .hero h1 { font-size: 2.8rem; font-weight: 700; margin: 0; animation: fadeInDown 0.8s ease forwards; }
    .hero p { font-size: 1.1rem; opacity: 0; margin: 0.8rem 0 0 0; font-weight: 300; animation: fadeInUp 0.8s ease 0.3s forwards; }
    .badge {
        display: inline-block; background: rgba(255,255,255,0.15);
        border: 1px solid rgba(255,255,255,0.3); border-radius: 20px;
        padding: 0.3rem 1rem; font-size: 0.8rem; margin-bottom: 1rem;
        animation: fadeInDown 0.6s ease forwards;
    }

    @keyframes fadeInDown { from { opacity:0; transform:translateY(-20px); } to { opacity:1; transform:translateY(0); } }
    @keyframes fadeInUp   { from { opacity:0; transform:translateY(20px);  } to { opacity:1; transform:translateY(0); } }
    @keyframes fadeInLeft { from { opacity:0; transform:translateX(-30px); } to { opacity:1; transform:translateX(0); } }
    @keyframes scaleIn    { from { opacity:0; transform:scale(0.8); }        to { opacity:1; transform:scale(1); } }
    @keyframes float      { 0%,100% { transform:translateY(0); } 50% { transform:translateY(-8px); } }
    @keyframes shimmer    { 0% { background-position:-200% center; } 100% { background-position:200% center; } }
    @keyframes gradientShift { 0%,100% { background-position:0% 50%; } 50% { background-position:100% 50%; } }
    @keyframes slideInRight  { from { opacity:0; transform:translateX(30px); } to { opacity:1; transform:translateX(0); } }
    @keyframes pulse { 0%,100% { transform:scale(1); } 50% { transform:scale(1.05); } }
    @keyframes typing { from { width:0; } to { width:100%; } }
    @keyframes blink  { 50% { border-color:transparent; } }

    .stat-card {
        background: white; border-radius: 16px; padding: 1.5rem;
        text-align: center; box-shadow: 0 2px 12px rgba(0,0,0,0.06);
        border: 1px solid #e8f0fe; transition: transform 0.3s, box-shadow 0.3s;
        animation: scaleIn 0.5s ease forwards; opacity: 0;
    }
    .stat-card:hover { transform: translateY(-6px) scale(1.02); box-shadow: 0 12px 30px rgba(21,101,192,0.15); }
    .stat-number {
        font-size: 2.2rem; font-weight: 700; line-height: 1;
        background: linear-gradient(135deg, #1565c0, #42a5f5);
        background-size: 200% auto; -webkit-background-clip: text;
        -webkit-text-fill-color: transparent; animation: gradientShift 3s ease infinite;
    }
    .stat-label { font-size: 0.8rem; color: #888; margin-top: 0.4rem; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px; }
    .stat-icon  { font-size: 1.5rem; margin-bottom: 0.5rem; animation: float 3s ease-in-out infinite; }

    /* UPLOAD ZONE */
    .upload-zone {
        background: white; border: 2.5px dashed #90caf9;
        border-radius: 16px; padding: 2rem; text-align: center;
        transition: all 0.3s; cursor: pointer; margin-bottom: 1rem;
    }
    .upload-zone:hover { border-color: #1565c0; background: #f0f8ff; transform: scale(1.01); }
    .upload-zone .icon { font-size: 2.5rem; animation: float 3s ease-in-out infinite; }
    .upload-zone h3 { color: #1565c0; margin: 0.5rem 0 0.2rem 0; font-size: 1rem; }
    .upload-zone p  { color: #999; font-size: 0.85rem; margin: 0; }

    /* CDC ACTIF */
    .cdc-active {
        background: linear-gradient(135deg, #e8f5e9, #f1f8e9);
        border: 2px solid #66bb6a; border-radius: 16px;
        padding: 1.2rem 1.5rem; margin-bottom: 1rem;
        animation: scaleIn 0.4s ease forwards;
    }
    .cdc-active .cdc-name { font-weight: 700; color: #2e7d32; font-size: 1rem; }
    .cdc-active .cdc-meta { font-size: 0.82rem; color: #666; margin-top: 0.3rem; }
    .cdc-badge {
        display: inline-block; background: #2e7d32; color: white;
        border-radius: 6px; padding: 0.15rem 0.6rem;
        font-size: 0.75rem; font-weight: 600; margin-bottom: 0.5rem;
    }

    .answer-card {
        background: white; border-radius: 16px; padding: 2rem;
        box-shadow: 0 4px 20px rgba(21,101,192,0.1);
        border-left: 5px solid #1565c0; margin-top: 1.5rem;
        animation: slideInRight 0.5s ease forwards;
    }
    .answer-header {
        display: flex; align-items: center; gap: 0.7rem;
        margin-bottom: 1rem; padding-bottom: 1rem; border-bottom: 1px solid #f0f4f8;
    }
    .typing-title {
        display: inline-block; overflow: hidden; white-space: nowrap;
        border-right: 3px solid #1565c0;
        animation: typing 0.8s steps(20) forwards, blink 0.8s step-end infinite;
        font-size: 1.1rem; font-weight: 600; color: #1a237e;
    }
    .answer-time { font-size: 0.78rem; color: #999; margin-left: auto; }
    .answer-text { color: #333; line-height: 1.8; font-size: 0.95rem; }

    .source-card {
        background: #fffde7; border: 1px solid #fff176; border-radius: 12px;
        padding: 1rem 1.2rem; margin: 0.5rem 0; font-size: 0.88rem;
        animation: fadeInUp 0.4s ease forwards; transition: transform 0.2s;
    }
    .source-card:hover { transform: translateX(4px); }
    .source-file { font-weight: 600; color: #f57f17; font-size: 0.85rem; }
    .source-text { color: #555; margin-top: 0.4rem; line-height: 1.6; }

    .history-item {
        background: white; border-radius: 12px; padding: 1rem 1.2rem;
        margin: 0.5rem 0; border: 1px solid #e8f0fe;
        transition: all 0.3s; animation: fadeInLeft 0.4s ease forwards; opacity: 0;
    }
    .history-item:hover { border-color: #1565c0; background: #f8fbff; transform: translateX(6px); box-shadow: 0 4px 12px rgba(21,101,192,0.1); }
    .history-q    { font-weight: 600; color: #1565c0; font-size: 0.88rem; margin-bottom: 0.3rem; }
    .history-a    { color: #666; font-size: 0.82rem; line-height: 1.5; }
    .history-time { font-size: 0.75rem; color: #bbb; margin-top: 0.3rem; }

    .empty-state { text-align: center; padding: 3rem 2rem; color: #aaa; }
    .empty-state .icon { font-size: 3rem; margin-bottom: 1rem; animation: float 3s ease-in-out infinite; }

    .section-title { font-size: 1.1rem; font-weight: 600; color: #1a237e; margin: 1.5rem 0 1rem 0; }

    .stButton > button {
        border-radius: 10px !important; font-weight: 600 !important;
        transition: all 0.25s !important;
    }
    .stButton > button:hover { transform: translateY(-2px) !important; box-shadow: 0 4px 12px rgba(21,101,192,0.2) !important; }
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #1565c0, #42a5f5, #1565c0) !important;
        background-size: 200% auto !important;
        animation: shimmer 2s linear infinite !important;
        border: none !important; color: white !important;
    }

    .tag { display: inline-block; background: #e8f0fe; color: #1565c0; border-radius: 6px; padding: 0.15rem 0.6rem; font-size: 0.78rem; font-weight: 600; margin-right: 0.3rem; }
    .progress-step { display: flex; align-items: center; gap: 0.8rem; padding: 0.5rem 0; font-size: 0.9rem; }
    .step-done   { color: #2e7d32; font-weight: 500; }
    .step-active { color: #1565c0; font-weight: 600; animation: pulse 1s ease-in-out infinite; }
</style>
""", unsafe_allow_html=True)

# SESSION STATE
for key, val in {
    'history': [], 'selected_question': '',
    'indexed': False, 'nb_chunks': 0,
    'total_questions': 0, 'current_cdc': None,
    'cdc_pages': 0
}.items():
    if key not in st.session_state:
        st.session_state[key] = val

#vérifier si un CDC est déjà indexé
pdfs = []
if os.path.exists("docs/"):
    pdfs = [f for f in os.listdir("docs/") if f.endswith('.pdf')]

if os.path.exists("vectorstore/index.faiss") and pdfs:
    st.session_state.indexed = True
    st.session_state.current_cdc = pdfs[0]
else:
    st.session_state.indexed = False
    st.session_state.current_cdc = None

# SIDEBAR
with st.sidebar:
    st.markdown("### 📋 CDC Analyzer")
    st.markdown("---")

    # Zone upload uniquement si aucun CDC chargé
    uploaded = None

    if not st.session_state.current_cdc:
        st.markdown("**📤 Charger un CDC**")

        uploaded = st.file_uploader(
            "Glissez votre PDF ici",
            type="pdf",
            accept_multiple_files=False,
            label_visibility="collapsed"
    )

    if uploaded and not st.session_state.indexed:
        # Vider l'ancien CDC
        if os.path.exists("docs/"):
            shutil.rmtree("docs/")
        os.makedirs("docs/")
        if os.path.exists("vectorstore/"):
            shutil.rmtree("vectorstore/")
        os.makedirs("vectorstore/")

        # Sauvegarder le nouveau
        file_path = os.path.join("docs", uploaded.name)
        with open(file_path, "wb") as f:
            f.write(uploaded.getbuffer())

        st.session_state.current_cdc = uploaded.name
        st.session_state.indexed = False
        st.session_state.history = []
        st.session_state.total_questions = 0
        st.success(f"✅ CDC chargé !")

        # Indexation automatique
        prog = st.empty()
        steps = [
            ("📂", "Lecture du CDC"),
            ("✂️", "Découpage en chunks"),
            ("🔢", "Génération embeddings"),
            ("💾", "Indexation FAISS"),
        ]
        docs = load_documents()
        if docs:
            chunks = []
            for i, (icon, label) in enumerate(steps):
                prog.markdown(f'<div class="progress-step step-active">⏳ {icon} {label}...</div>', unsafe_allow_html=True)
                time.sleep(0.3)
                if i == 1:
                    chunks = split_documents(docs)
                elif i == 3:
                    create_vectorstore(chunks)
                prog.markdown(f'<div class="progress-step step-done">✅ {icon} {label}</div>', unsafe_allow_html=True)
                time.sleep(0.15)
            prog.empty()
            st.session_state.indexed = True
            st.session_state.nb_chunks = len(chunks)
            st.session_state.cdc_pages = len(docs)
            st.success("🎉 Prêt à analyser !")
            st.rerun()

    st.markdown("---")

    # CDC actif
    if st.session_state.current_cdc:
        st.markdown(f"""
        <div class="cdc-active">
            <div class="cdc-badge">✅ CDC ACTIF</div>
            <div class="cdc-name">📄 {st.session_state.current_cdc}</div>
            <div class="cdc-meta">
                📄 {st.session_state.cdc_pages} pages &nbsp;·&nbsp;
                ✂️ {st.session_state.nb_chunks} chunks
            </div>
        </div>""", unsafe_allow_html=True)

        if st.button("🔄 Changer de CDC", use_container_width=True):
            shutil.rmtree("docs/", ignore_errors=True)
            shutil.rmtree("vectorstore/", ignore_errors=True)
            os.makedirs("docs/")
            os.makedirs("vectorstore/")
            st.session_state.indexed = False
            st.session_state.current_cdc = None
            st.session_state.history = []
            st.session_state.total_questions = 0
            st.session_state.nb_chunks = 0
            st.session_state.cdc_pages = 0
            st.rerun()
    else:
        st.markdown("""<div class="empty-state" style="padding:1rem">
            <div class="icon">📂</div>
            <p style="font-size:0.85rem">Aucun CDC chargé</p>
        </div>""", unsafe_allow_html=True)

    st.markdown("---")
    if st.session_state.history:
        st.markdown("**🕘 Historique**")
        for i, item in enumerate(reversed(st.session_state.history[-4:])):
            if st.button(f"↩ {item['question'][:28]}...", key=f"h_{i}", use_container_width=True):
                st.session_state.selected_question = item['question']
                st.rerun()

    st.markdown("---")
    st.markdown('<span class="tag">Llama 3.3 70B</span><span class="tag">FAISS</span><span class="tag">MiniLM</span>', unsafe_allow_html=True)

# HERO
st.markdown("""
<div class="hero">
    <canvas id="heroCanvas"></canvas>
    <div class="hero-content">
        <h1>📋 CDC Analyzer</h1>
        <p>Chargez votre Cahier des Charges et analysez-le avec l'Intelligence Artificielle</p>
    </div>
</div>
<script>
setTimeout(function() {
    const canvas = document.getElementById('heroCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    canvas.width = canvas.parentElement.offsetWidth;
    canvas.height = canvas.parentElement.offsetHeight;
    const particles = Array.from({length: 50}, () => ({
        x: Math.random() * canvas.width, y: Math.random() * canvas.height,
        r: Math.random() * 2.5 + 0.5,
        dx: (Math.random()-0.5)*0.6, dy: (Math.random()-0.5)*0.6,
        alpha: Math.random()*0.4+0.1
    }));
    function draw() {
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        particles.forEach(p => {
            ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, Math.PI*2);
            ctx.fillStyle = 'rgba(255,255,255,'+p.alpha+')'; ctx.fill();
            p.x += p.dx; p.y += p.dy;
            if (p.x<0||p.x>canvas.width) p.dx*=-1;
            if (p.y<0||p.y>canvas.height) p.dy*=-1;
        });
        requestAnimationFrame(draw);
    }
    draw();
}, 800);
</script>
""", unsafe_allow_html=True)

# STATS
col1, col2, col3, col4 = st.columns(4)
cdc_name = st.session_state.current_cdc[:20]+"..." if st.session_state.current_cdc and len(st.session_state.current_cdc) > 20 else (st.session_state.current_cdc or "—")
for col, (icon, val, label) in zip(
    [col1, col2, col3, col4],
    [
        ("📄", cdc_name, "CDC Chargé"),
        ("✂️", st.session_state.nb_chunks, "Chunks"),
        ("💬", st.session_state.total_questions, "Questions"),
        ("🟢" if st.session_state.indexed else "🟡",
         "Prêt" if st.session_state.indexed else "En attente", "Système"),
    ]
):
    with col:
        st.markdown(f"""<div class="stat-card">
            <div class="stat-icon">{icon}</div>
            <div class="stat-number" style="font-size:{'1.1rem' if label=='CDC Chargé' else '2.2rem'}">{val}</div>
            <div class="stat-label">{label}</div>
        </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Si pas de CDC chargé
if not st.session_state.indexed or not st.session_state.current_cdc:
    st.markdown("""
    <div style="text-align:center; padding: 4rem 2rem; background: white; border-radius: 20px; border: 2px dashed #90caf9;">
        <div style="font-size:4rem; animation: float 3s ease-in-out infinite;">📂</div>
        <h2 style="color:#1565c0; margin: 1rem 0 0.5rem 0;">Commencez par charger votre CDC</h2>
        <p style="color:#999; font-size:0.95rem;">Glissez votre fichier PDF dans la barre latérale gauche</p>
        <p style="color:#bbb; font-size:0.85rem; margin-top:0.5rem;">Le système l'analysera automatiquement</p>
    </div>
    <style>
    @keyframes float { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-10px)} }
    </style>
    """, unsafe_allow_html=True)
else:
    # LAYOUT PRINCIPAL
    left_col, right_col = st.columns([3, 2])

    with left_col:
        st.markdown('<div class="section-title">💡 Questions fréquentes</div>', unsafe_allow_html=True)
        questions = [
            "Quelles sont les technologies recommandées ?",
            "Quelles sont les contraintes techniques ?",
            "Quels sont les livrables attendus ?",
            "Quel est le planning du projet ?",
            "Quelles sont les fonctionnalités principales ?",
            "Quelles sont les exigences de sécurité ?",
        ]
        c1, c2 = st.columns(2)
        for i, q in enumerate(questions):
            with (c1 if i % 2 == 0 else c2):
                if st.button(q, key=f"q_{i}", use_container_width=True):
                    st.session_state.selected_question = q
                    st.rerun()

        st.markdown('<div class="section-title">💬 Posez votre question</div>', unsafe_allow_html=True)
        question = st.text_area("", value=st.session_state.selected_question,
                                 placeholder="Ex: Quelles sont les contraintes techniques du projet ?",
                                 height=110, label_visibility="collapsed")

        b1, b2, _ = st.columns([2, 1, 3])
        with b1:
            analyser = st.button("🔍 Analyser", type="primary", use_container_width=True)
        with b2:
            if st.button("🗑️", use_container_width=True):
                st.session_state.selected_question = ''
                st.rerun()

        if analyser:
            if not question.strip():
                st.warning("⚠️ Entrez une question.")
            else:
                start = time.time()
                placeholder = st.empty()
                dots = ["🧠 Analyse", "🧠 Analyse.", "🧠 Analyse..", "🧠 Analyse..."]
                with st.spinner(""):
                    for _ in range(3):
                        for d in dots:
                            placeholder.markdown(f"**{d}**")
                            time.sleep(0.12)
                    vectorstore = load_vectorstore()
                    chain, retriever = create_rag_chain(vectorstore)
                    response = chain.invoke(question)
                    source_docs = retriever.invoke(question)
                placeholder.empty()
                elapsed = round(time.time() - start, 1)
                st.session_state.total_questions += 1
                st.session_state.selected_question = ''
                st.session_state.history.append({
                    "question": question, "answer": response,
                    "sources": source_docs,
                    "time": datetime.now().strftime("%H:%M"),
                    "elapsed": elapsed
                })
                st.rerun()

        if st.session_state.history:
            last = st.session_state.history[-1]
            st.markdown(f"""
            <div class="answer-card">
                <div class="answer-header">
                    <span class="typing-title">🤖 Réponse de l'IA</span>
                    <span class="answer-time">⏱️ {last['elapsed']}s &nbsp;|&nbsp; 🕐 {last['time']}</span>
                </div>
                <div class="answer-text">{last['answer'].replace(chr(10), '<br>')}</div>
            </div>""", unsafe_allow_html=True)

            with st.expander("📚 Sources utilisées"):
                for doc in last['sources']:
                    page = doc.metadata.get('page', '?')
                    source = os.path.basename(doc.metadata.get('source', ''))
                    st.markdown(f"""<div class="source-card">
                        <div class="source-file">📄 {source} — Page {page}</div>
                        <div class="source-text">{doc.page_content[:280]}...</div>
                    </div>""", unsafe_allow_html=True)

    with right_col:
        st.markdown('<div class="section-title">🕘 Historique des échanges</div>', unsafe_allow_html=True)
        if not st.session_state.history:
            st.markdown("""<div class="empty-state">
                <div class="icon">💬</div>
                <p>Aucune question posée encore.</p>
            </div>""", unsafe_allow_html=True)
        else:
            for item in reversed(st.session_state.history):
                st.markdown(f"""<div class="history-item">
                    <div class="history-q">❓ {item['question']}</div>
                    <div class="history-a">{item['answer'][:120].replace(chr(10),' ')}...</div>
                    <div class="history-time">🕐 {item['time']} &nbsp;·&nbsp; ⏱️ {item['elapsed']}s</div>
                </div>""", unsafe_allow_html=True)
            if st.button("🗑️ Effacer l'historique", use_container_width=True):
                st.session_state.history = []
                st.session_state.total_questions = 0
                st.rerun()

st.markdown("---")
st.markdown("""<div style="text-align:center;color:#aaa;font-size:0.82rem;padding:0.5rem 0">
    CDC Analyzer &nbsp;·&nbsp; Système RAG &nbsp;·&nbsp; IA Générative 2026 &nbsp;·&nbsp;
    <span style="color:#1565c0;font-weight:600">Manar Salah</span>
</div>""", unsafe_allow_html=True)