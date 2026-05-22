import os
import sys

import streamlit as st

from docx import Document
from PyPDF2 import PdfReader

sys.path.append(
    os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            ".."
        )
    )
)

from ai.resume_analyzer import (
    analisar_curriculo,
    gerar_feedback_ia,
    otimizar_curriculo_ia
)

st.set_page_config(

    page_title=
        "Currículo Inteligente IA",

    layout="wide"
)

st.markdown(
    """
    <style>

    section[data-testid="stSidebar"] {
        width: 220px !important;
    }

    section[data-testid="stSidebar"] * {
        font-size: 12px !important;
    }

    section[data-testid="stSidebar"] h1 {
        font-size: 16px !important;
    }

    .block-container {
        padding-top: 2rem;
    }

    </style>
    """,

    unsafe_allow_html=True
)

with st.sidebar:

    st.title(
        "🤖 Currículo Inteligente IA"
    )

    st.markdown(
        """
        ### ⚙️ Tecnologias

        - Python
        - Streamlit
        - OpenRouter
        - NLP
        - PyPDF2
        - IA Generativa

        ---

        ### 🛠️ Funcionalidades

        - ATS Score
        - Skills Match
        - Feedback Inteligente
        - Otimização com IA
        - Download DOCX

        ---

        Desenvolvido por Yasmim Azevedo.
        """
    )

st.title(
    "🤖 Currículo Inteligente IA"
)

st.markdown(
    """
    Compare seu currículo com vagas
    usando Inteligência Artificial.
    """
)


def extrair_texto_pdf(pdf_file):

    leitor = PdfReader(pdf_file)

    texto = ""

    for pagina in leitor.pages:

        texto += pagina.extract_text()

    return texto


uploaded_file = st.file_uploader(

    "📄 Envie seu currículo PDF",

    type=["pdf"]
)

vaga_texto = st.text_area(

    "📋 Cole a descrição da vaga",

    height=250
)

if uploaded_file and vaga_texto:

    texto_cv = extrair_texto_pdf(
        uploaded_file
    )

    if "resultado" not in st.session_state:

        with st.spinner(
            "🤖 Analisando currículo..."
        ):

            st.session_state[
                "resultado"
            ] = analisar_curriculo(

                texto_cv,
                vaga_texto
            )

    if "feedback_ia" not in st.session_state:

        with st.spinner(
            "🤖 IA gerando feedback..."
        ):

            st.session_state[
                "feedback_ia"
            ] = gerar_feedback_ia(

                texto_cv,
                vaga_texto
            )

    if (
        "curriculo_otimizado"
        not in st.session_state
    ):

        st.session_state[
            "curriculo_otimizado"
        ] = None

    resultado = st.session_state[
        "resultado"
    ]

    feedback_ia = st.session_state[
        "feedback_ia"
    ]

    st.divider()

    st.subheader(
        "🤖 Resultado da análise"
    )

    col1, col2, col3 = st.columns(3)

    score = resultado["score"]

    with col1:

        if score >= 70:

            st.success(
                f"🎯 Score ATS: {score}%"
            )

        elif score >= 40:

            st.warning(
                f"🎯 Score ATS: {score}%"
            )

        else:

            st.error(
                f"🎯 Score ATS: {score}%"
            )

    with col2:

        st.metric(

            "✅ Skills Match",

            len(
                resultado[
                    "palavras_encontradas"
                ]
            )
        )

    with col3:

        st.metric(

            "❌ Skills Faltando",

            len(
                resultado[
                    "palavras_faltando"
                ]
            )
        )

    st.progress(
        score / 100
    )

    col1, col2 = st.columns(2)

    with col1:

        st.subheader(
            "✅ Skills encontradas"
        )

        for skill in resultado[
            "palavras_encontradas"
        ]:

            st.success(
                skill.upper()
            )

    with col2:

        st.subheader(
            "❌ Skills faltando"
        )

        for skill in resultado[
            "palavras_faltando"
        ]:

            st.error(
                skill.upper()
            )

    st.divider()

    st.subheader(
        "🤖 Feedback Inteligente da IA"
    )

    st.info(
        feedback_ia
    )

    st.divider()

    st.subheader(
        "✨ Otimização com IA"
    )

    if st.button(
        "🚀 Otimizar Currículo"
    ):

        with st.spinner(
            "✨ IA otimizando currículo..."
        ):

            st.session_state[
                "curriculo_otimizado"
            ] = otimizar_curriculo_ia(

                texto_cv,
                vaga_texto,

                resultado[
                    "palavras_encontradas"
                ]
            )

    if st.session_state[
        "curriculo_otimizado"
    ]:

        st.success(
            "✅ Currículo otimizado!"
        )

        st.text_area(

            "✨ Currículo otimizado",

            st.session_state[
                "curriculo_otimizado"
            ],

            height=400
        )

        doc = Document()

        doc.add_heading(

            "Currículo Otimizado",

            level=1
        )

        doc.add_paragraph(

            st.session_state[
                "curriculo_otimizado"
            ]
        )

        doc_path = (
            "curriculo_otimizado.docx"
        )

        doc.save(
            doc_path
        )

        with open(
            doc_path,
            "rb"
        ) as docx_file:

            st.download_button(

                label=
                    "📥 Baixar Currículo .docx",

                data=docx_file,

                file_name=
                    "curriculo_otimizado.docx",

                mime=
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )