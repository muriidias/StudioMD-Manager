# StudioMD Manager

![Logo do StudioMD](docs/images/logo-studiomd.png)

Sistema desktop para organizar o atendimento e a produção do Studio MD em um só lugar. O projeto reúne clientes, produtos, orçamentos, pedidos, pagamentos e ferramentas de preparação de imagens numa interface voltada ao uso diário no Windows.

> Projeto em desenvolvimento. O repositório contém o código-fonte; bancos de dados, informações de clientes, backups e executáveis não são enviados ao GitHub.

## Visão geral

![Dashboard do StudioMD Manager](docs/images/dashboard.png)

O Dashboard apresenta uma visão rápida dos clientes cadastrados, pedidos ativos e concluídos, orçamentos pendentes, valores recebidos e próximas entregas.

## Principais recursos

- Cadastro e pesquisa de clientes
- Cadastro de produtos e valores
- Criação e acompanhamento de orçamentos
- Conversão de orçamento aprovado em pedido
- Controle de pedidos, prazos e prioridades
- Registro de pagamentos parciais e histórico financeiro
- Geração de PDF com dados personalizados do Studio MD
- QR Code PIX opcional nos orçamentos
- Ferramentas para redimensionamento e marca-d'água em imagens
- Login administrativo e recuperação de acesso
- Banco de dados local com backups automáticos

## Tecnologias

- Python
- CustomTkinter
- SQLite
- Pillow
- FPDF
- QRCode
- PyInstaller

## Executar o projeto

### 1. Criar o ambiente Python

No PowerShell, dentro da pasta do projeto:

```powershell
py -m venv .venv
```

### 2. Instalar as dependências

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Abrir o sistema

```powershell
.\run.bat
```

Na primeira abertura, o sistema solicitará a criação do administrador. Guarde o código de recuperação apresentado.

## Gerar o aplicativo para Windows

Instale as dependências de compilação e execute:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\build_windows.bat
```

O aplicativo será criado em `dist\StudioMD Manager`.

## Armazenamento dos dados

Os cadastros e configurações ficam fora da pasta do código, em:

```text
%LOCALAPPDATA%\StudioMD Manager
```

Isso evita que dados reais sejam incluídos acidentalmente no repositório.

## Status

Versão atual: **0.4.1**

Desenvolvido para apoiar a rotina do Studio MD.
