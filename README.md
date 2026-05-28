# 🧠 CDC Analyzer — Analyse Intelligente de Cahiers des Charges

> Système RAG (Retrieval-Augmented Generation) pour l'analyse automatique de cahiers des charges informatiques en PDF. Posez vos questions en langage naturel, obtenez des réponses précises avec les sources citées.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat&logo=python&logoColor=white)
![LangChain](https://img.shields.io/badge/LangChain-LCEL-1C3C3C?style=flat&logo=chainlink&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.57-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![FAISS](https://img.shields.io/badge/FAISS-vectorstore-0078D4?style=flat&logo=meta&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-Llama_3.3_70B-F55036?style=flat&logo=groq&logoColor=white)

---

## 📌 Description

CDC Analyzer est un système intelligent développé dans le cadre du module **IA Générative** (Année universitaire 2025–2026). Il permet à un développeur ou chef de projet de charger son cahier des charges au format PDF et d'obtenir des réponses précises à ses questions, avec citation de la source (nom du fichier + numéro de page).

### Exemples de questions posables
- *"Quelles sont les contraintes techniques du projet ?"*
- *"Quels sont les livrables attendus et le planning ?"*
- *"Quelles sont les exigences de sécurité ?"*
- *"Quelles sont les fonctionnalités principales du système ?"*

---

## ⚙️ Architecture du pipeline RAG

```
PDF chargé
    │
    ▼
[PyPDFLoader] ──── Extraction texte + métadonnées (page, fichier)
    │
    ▼
[RecursiveCharacterTextSplitter] ──── Chunks de 800 tokens, overlap 150
    │
    ▼
[HuggingFaceEmbeddings - MiniLM-L6-v2] ──── Vecteurs 384 dimensions
    │
    ▼
[FAISS] ──── Stockage vectoriel local
    │
    ▼  ◄─── Question utilisateur (vectorisée)
[Retrieval top-k=4] ──── 4 chunks les plus proches (similarité cosinus)
    │
    ▼
[Prompt Engineering] ──── Question + contexte injecté
    │
    ▼
[Llama 3.3 70B via Groq API - temperature=0.2]
    │
    ▼
Réponse précise + sources citées
```

---

## 🛠️ Technologies utilisées

| Composant | Technologie | Rôle |
|-----------|-------------|------|
| Interface | Streamlit 1.57 | UI web interactive avec animations |
| LLM | Llama 3.3 70B / Groq | Génération des réponses |
| Embeddings | MiniLM-L6-v2 | Vectorisation sémantique |
| Base vectorielle | FAISS | Stockage et recherche de vecteurs |
| Chargement PDF | PyPDFLoader | Extraction du texte |
| Orchestration | LangChain LCEL | Pipeline RAG |
| Langage | Python 3.11 | Développement |

---

## 📂 Structure du projet

```
cdc-analyzer/
├── app.py               # Interface Streamlit (UI, animations, upload, historique)
├── rag_pipeline.py      # Pipeline RAG complet (chunking, embeddings, FAISS, LangChain)
├── docs/                # Dossier contenant le PDF du CDC chargé
├── vectorstore/         # Index FAISS sauvegardé automatiquement
├── .env                 # Configuration sécurisée de la clé API Groq
└── requirements.txt     # Dépendances Python
```

---

## 🚀 Installation et lancement

```bash
# 1. Cloner le dépôt
git clone https://github.com/Manar-Salah/cdc-analyzer.git
cd cdc-analyzer

# 2. Créer un environnement virtuel
python -m venv venv
source venv/bin/activate  # Windows : venv\Scripts\activate

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Configurer la clé API Groq
echo "GROQ_API_KEY=ta_clé_ici" > .env

# 5. Lancer l'application
streamlit run app.py
```

---

## ✅ Résultats

| Critère | Résultat |
|---------|----------|
| Précision des réponses | Élevée — ancrées dans le document |
| Temps de réponse | 2 à 5 secondes (API Groq) |
| Citation des sources | Nom du fichier + numéro de page |
| Gestion de l'incertitude | Signale clairement si info absente |

---

## 👩‍💻 Auteure

**Manar Salah** — Étudiante ingénieure, spécialisation IA & Data Science  
📍 Tunisie | [GitHub](https://github.com/Manar-Salah) | [LinkedIn](https://www.linkedin.com/in/manar-salah-3a977b1a1/) | [Email](mailto:manarsalaah2@gmail.com)
