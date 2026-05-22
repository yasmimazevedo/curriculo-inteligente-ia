import os
import re
import unicodedata

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(

    api_key=os.getenv(
        "OPENROUTER_API_KEY"
    ),

    base_url=
        "https://openrouter.ai/api/v1"
)

STOPWORDS = [

    "de",
    "da",
    "do",
    "das",
    "dos",
    "e",
    "em",
    "para",
    "com",
    "a",
    "o",
    "as",
    "os",
    "um",
    "uma"
]


def limpar_texto(texto):

    texto = texto.lower()

    texto = unicodedata.normalize(
        "NFKD",
        texto
    ).encode(
        "ascii",
        "ignore"
    ).decode(
        "utf-8"
    )

    texto = re.sub(
        r"[^a-zA-Z0-9\s]",
        " ",
        texto
    )

    texto = re.sub(
        r"\s+",
        " ",
        texto
    )

    return texto.strip()


def extrair_skills_ia(
    texto_vaga
):

    prompt = f"""
    Você é um sistema ATS.

    Extraia SOMENTE as skills
    EXPLICITAMENTE mencionadas
    na vaga abaixo.

    NÃO invente.
    NÃO deduza.
    NÃO complemente.
    NÃO sugira.
    NÃO adicione competências relacionadas.

    Extraia apenas:
    - tecnologias
    - ferramentas
    - habilidades
    - competências
    - áreas técnicas

    que estejam ESCRITAS
    na vaga.

    Regras:

    - retorne apenas lista
    - separado por vírgula
    - tudo minúsculo
    - sem frases
    - sem explicações
    - sem markdown
    - sem categorias
    - sem repetir skills

    VAGA:
    {texto_vaga}
    """


    resposta = gerar_resposta_ia(
        prompt
    )

    skills = [

        skill.strip()

        for skill in resposta.split(",")
    ]

    return skills


def analisar_curriculo(
    texto_cv,
    texto_vaga
):

    skills_relevantes = (
        extrair_skills_ia(
            texto_vaga
        )
    )


    palavras_encontradas = []

    palavras_faltando = []

    skills_relevantes = (
        extrair_skills_ia(
            texto_vaga
        )
    )

    palavras_encontradas = []

    palavras_faltando = []

    for skill in skills_relevantes:

        prompt_skill = f"""
        Você é um sistema ATS.

        Analise o currículo abaixo.

        Verifique se a skill:

        "{skill}"

        está presente no currículo,
        mesmo que escrita com
        palavras diferentes,
        sinônimos ou contexto parecido.

        Responda APENAS:
        SIM
        ou
        NÃO

        CURRÍCULO:
        {texto_cv}
        """

        resposta = gerar_resposta_ia(
            prompt_skill
        ).strip().upper()

        if "SIM" in resposta:

            palavras_encontradas.append(
                skill
            )

        else:

            palavras_faltando.append(
                skill
            )

    total_palavras = len(
        set(skills_relevantes)
    )

    total_encontradas = len(
        palavras_encontradas
    )

    score = 0

    if total_palavras > 0:

        score = (
            total_encontradas
            / total_palavras
        ) * 100

    return {

        "score": round(score, 2),

        "palavras_encontradas":

            sorted(
                set(
                    palavras_encontradas
                )
            ),

        "palavras_faltando":

            sorted(
                set(
                    palavras_faltando
                )
            )
    }


def gerar_resposta_ia(prompt):

    resposta = client.chat.completions.create(

        model="openai/gpt-oss-120b",

        messages=[

            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    return resposta.choices[
        0
    ].message.content


def gerar_feedback_ia(
    texto_cv,
    texto_vaga
):

    prompt = f"""
    Você é um recrutador sênior especialista em tecnologia e ATS.

    Analise o currículo abaixo comparando com a vaga fornecida.

    Faça uma análise profissional, objetiva e organizada.

    Retorne:

    1. Compatibilidade geral

    2. Pontos fortes

    3. Pontos fracos

    4. Skills faltando

    5. Sugestões para melhorar o currículo

    6. Como aumentar as chances na vaga

    Seja detalhado, mas direto.

    CURRÍCULO:
    {texto_cv}

    VAGA:
    {texto_vaga}
    """

    return gerar_resposta_ia(
        prompt
    )


def otimizar_curriculo_ia(
    texto_cv,
    texto_vaga,
    skills_reais
):

    prompt = f"""
    Você é um especialista em currículos ATS.

    Otimize o currículo abaixo para a vaga fornecida.

    REGRAS OBRIGATÓRIAS:

    - NÃO invente experiências
    - NÃO invente tecnologias
    - NÃO invente projetos
    - NÃO adicione skills inexistentes
    - NÃO mencione ferramentas
      fora da lista permitida

    - Use SOMENTE as skills reais
      fornecidas

    - NÃO use markdown
    - NÃO use ###
    - NÃO use **
    - NÃO use tabelas
    - NÃO use separadores como ---

    - Retorne apenas texto simples
    - Organize em formato de
      currículo profissional

    SKILLS REAIS:
    {skills_reais}

    Seu trabalho é apenas:

    - reorganizar
    - melhorar escrita
    - melhorar clareza
    - deixar ATS-friendly
    - destacar experiências reais

    CURRÍCULO:
    {texto_cv}

    VAGA:
    {texto_vaga}
    """

    return gerar_resposta_ia(
        prompt
    )