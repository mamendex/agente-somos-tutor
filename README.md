# Tutor Diagnostico

Primeiro prototipo de um agente didatico no terminal.

Ele recebe um tema, busca informacoes na web, cria um resumo curto, aplica 5 perguntas de diagnostico e depois explica o assunto de acordo com as respostas do usuario.

## Como rodar

1. Crie e ative um ambiente virtual:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Instale a dependencia:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

3. Defina sua chave da OpenAI:

```powershell
$env:OPENAI_API_KEY="sua_chave_aqui"
```

4. Execute:

```powershell
python tutor_diagnostico.py
```

Opcionalmente, voce pode trocar o modelo:

```powershell
$env:OPENAI_MODEL="gpt-5"
python tutor_diagnostico.py
```
