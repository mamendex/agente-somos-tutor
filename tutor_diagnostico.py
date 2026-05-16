import os
import sys
from textwrap import dedent
from typing import Any


MODEL = os.getenv("OPENAI_MODEL", "gpt-5")


SYSTEM_PROMPT = """
Voce e o Tutor Diagnostico, um agente didatico em portugues.

Seu objetivo e ensinar qualquer tema de forma personalizada:
1. receber um tema;
2. buscar informacoes confiaveis;
3. resumir o assunto em um paragrafo curto de 2 ou 3 linhas;
4. avisar que fara um pequeno teste antes da explicacao detalhada;
5. apresentar 5 perguntas, da mais basica para a mais avancada;
6. apos receber respostas, corrigir, estimar o nivel do usuario e explicar o tema no nivel adequado;
7. reforcar os subtemas em que o usuario errou ou acertou parcialmente.

Regras:
- Seja claro, paciente e encorajador.
- Nao de as respostas junto com as perguntas.
- Peca para o usuario responder numerando de 1 a 5.
- Ao corrigir, classifique cada resposta como correta, parcialmente correta ou incorreta.
- Pontue: correta = 1, parcialmente correta = 0,5, incorreta = 0.
- Classifique: 0 a 1,5 iniciante; 2 a 3,5 intermediario; 4 a 5 avancado.
- Sempre explique por que uma resposta esta incompleta ou incorreta.
- Use exemplos concretos.
- Quando usar busca, cite brevemente as fontes consultadas ao final da resposta inicial.
"""


def require_api_key() -> None:
    if os.getenv("OPENAI_API_KEY"):
        return

    print(
        dedent(
            """
            OPENAI_API_KEY nao encontrada.

            Defina sua chave antes de rodar:

              PowerShell:
                $env:OPENAI_API_KEY="sua_chave_aqui"

              Prompt de comando:
                set OPENAI_API_KEY=sua_chave_aqui
            """
        ).strip()
    )
    sys.exit(1)


def create_client() -> Any:
    try:
        from openai import OpenAI
    except ImportError:
        print(
            dedent(
                """
                A biblioteca openai nao esta instalada.

                Instale antes de rodar:

                  pip install -r requirements.txt
                """
            ).strip()
        )
        sys.exit(1)

    return OpenAI()


def call_model(client: Any, prompt: str, *, use_web_search: bool = False) -> str:
    tools = [{"type": "web_search"}] if use_web_search else []

    response = client.responses.create(
        model=MODEL,
        instructions=SYSTEM_PROMPT,
        tools=tools,
        input=prompt,
    )

    return response.output_text.strip()


def generate_diagnostic(client: Any, topic: str) -> str:
    prompt = f"""
    O usuario quer aprender este tema:

    {topic}

    Faca uma busca por informacoes confiaveis e responda exatamente com:
    1. Um resumo inicial em um unico paragrafo de 2 ou 3 linhas.
    2. Um aviso curto dizendo que voce fara um teste diagnostico antes da explicacao detalhada.
    3. Cinco perguntas numeradas de 1 a 5, da mais basica para a mais avancada.
    4. Uma linha final pedindo que o usuario responda numerando de 1 a 5.
    5. Fontes consultadas, com ate 3 itens.

    Nao explique o tema em detalhes ainda.
    Nao inclua gabarito.
    """
    return call_model(client, dedent(prompt).strip(), use_web_search=True)


def explain_from_answers(client: Any, topic: str, diagnostic: str, answers: str) -> str:
    prompt = f"""
    Tema:
    {topic}

    Resumo e perguntas apresentados ao usuario:
    {diagnostic}

    Respostas do usuario:
    {answers}

    Agora corrija o teste e ensine o tema.

    Use este formato:

    **Correcao do Teste**
    - Corrija cada uma das 5 respostas.
    - Diga se esta correta, parcialmente correta ou incorreta.
    - Explique brevemente o motivo.

    **Pontuacao e Nivel**
    - Mostre a pontuacao em 5.
    - Classifique como iniciante, intermediario ou avancado.

    **Explicacao Adaptada**
    - Explique o tema no nivel identificado.

    **Pontos Para Reforcar**
    - Reforce os subtemas das respostas incorretas ou parcialmente corretas.

    **Resumo Final**
    - Termine com ate 3 frases.
    - Sugira um proximo passo de estudo.
    """
    return call_model(client, dedent(prompt).strip(), use_web_search=False)


def main() -> None:
    require_api_key()
    client = create_client()

    print("Tutor Diagnostico")
    print("Digite um tema para aprender. Exemplo: Como funcionam os agentes de IA?")
    topic = input("\nTema: ").strip()

    if not topic:
        print("Nenhum tema informado.")
        return

    print("\nBuscando e preparando o teste...\n")
    diagnostic = generate_diagnostic(client, topic)
    print(diagnostic)

    print("\nCole suas respostas abaixo. Quando terminar, pressione Enter duas vezes.\n")
    lines: list[str] = []
    while True:
        line = input()
        if not line.strip():
            break
        lines.append(line)

    answers = "\n".join(lines).strip()
    if not answers:
        print("Nenhuma resposta informada.")
        return

    print("\nCorrigindo e preparando a explicacao personalizada...\n")
    explanation = explain_from_answers(client, topic, diagnostic, answers)
    print(explanation)


if __name__ == "__main__":
    main()
