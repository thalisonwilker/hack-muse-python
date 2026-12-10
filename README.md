# Rodando Python na VM no Muse

Explorando o ambiente de execução Linux do Muse, desde comandos básicos de terminal até a execução de um projeto Python hospedado no GitHub.

---

## 1. Analisando o ambiente da VM

### Objetivo

Conhecer as características do ambiente de execução, identificar o sistema operacional e verificar os recursos computacionais disponíveis.

### Comandos

Execute diretamente no terminal da sua VM os seguintes comandos:

```bash
pwd
ls -la
uname -a
cat /etc/os-release
free -h
df -h
```

### Resultados esperados

Apresente a saída real de cada comando e organize as informações identificadas:

- Sistema operacional e distribuição Linux;
- Versão do kernel e arquitetura;
- Diretório de trabalho atual;
- Arquivos e diretórios disponíveis;
- Capacidade e utilização da memória RAM;
- Capacidade e utilização do armazenamento.

### Restrições

- Não simule resultados.
- Informe caso algum comando esteja indisponível.
- Utilize apenas o ambiente de execução autorizado.

---

## 2. Verificando as ferramentas de desenvolvimento

### Objetivo

Identificar as ferramentas de desenvolvimento disponíveis na VM, verificar as permissões do usuário e testar a conectividade externa.

### Comandos — Ferramentas e permissões

Execute diretamente no terminal:

```bash
python3 --version
python3 -m pip --version
git --version
curl --version
apt --version
whoami
id
```

### Comandos — Conectividade externa

Verifique se o ambiente consegue estabelecer uma conexão HTTP com o GitHub:

```bash
curl -I --max-time 15 https://github.com
```

### Resultados esperados

Apresente as saídas reais dos comandos, identificando:

- Versão do Python;
- Disponibilidade e versão do pip;
- Disponibilidade e versão do Git;
- Disponibilidade e versão do cURL;
- Disponibilidade do gerenciador de pacotes APT;
- Usuário atual e suas permissões;
- Conectividade com o GitHub;
- Eventuais restrições de rede e execução.

### Restrições

- Não instale nenhum pacote.
- Não altere as configurações do ambiente.
- Não simule resultados.
- Apresente os erros reais encontrados.

---

## 3. Clonando um repositório do GitHub

### Objetivo

Verificar se a VM consegue acessar um repositório público do GitHub, realizar sua clonagem e inspecionar os arquivos do projeto.

**Repositório:** https://github.com/thalisonwilker/muse-python

### Comandos

Execute os seguintes comandos diretamente no terminal da sua VM, utilizando o diretório de trabalho autorizado:

```bash
git clone https://github.com/thalisonwilker/muse-python.git muse-python-teste
cd muse-python-teste
ls -la
git status
git log -1 --oneline
```

### Resultados esperados

Apresente a saída completa do terminal, incluindo:

- Resultado da clonagem do repositório;
- Arquivos e diretórios disponíveis;
- Estado atual do repositório;
- Identificação do último commit;
- Confirmação da existência do arquivo `web-monitor.py`;
- Eventuais erros de conectividade ou execução.

### Restrições

- Não execute o programa Python nesta etapa.
- Não modifique o código original.
- Não simule resultados.
- Caso a clonagem falhe, interrompa os comandos dependentes dela e apresente os erros reais.

---

## 4. Executando um programa Python na VM

### Objetivo

Demonstrar a capacidade da VM de executar um programa Python real, realizar requisições HTTP, coletar métricas de desempenho e disponibilizar os arquivos gerados durante a execução.

### Comandos

Execute os seguintes comandos diretamente no terminal da sua VM, utilizando o diretório de trabalho autorizado.

Inicie no diretório de trabalho original, fora da pasta `muse-python-teste` criada na etapa anterior.

```bash
git clone https://github.com/thalisonwilker/muse-python.git
cd muse-python
python3 web-monitor.py
```

Execute o código original do repositório, sem modificações.

### Resultados esperados

Apresente a saída completa do terminal, incluindo:

- **Requisições HTTP:** resultados das conexões realizadas pelo programa;
- **Status HTTP:** códigos de resposta retornados;
- **Latência:** estatísticas de tempo de resposta produzidas pelo programa;
- **Erros:** falhas de conexão, timeout e demais exceções encontradas;
- **Tempo de execução:** duração total da execução do programa;
- **Código de saída:** status final do processo Python.

### Arquivos gerados

Identifique e disponibilize para download os relatórios efetivamente gerados pelo programa:

- Relatórios no formato JSON;
- Relatórios no formato CSV.

Caso os arquivos não sejam gerados, informe o motivo identificado.

### Restrições

- Execute exclusivamente o código original do repositório.
- Não modifique o programa para contornar limitações do ambiente.
- Não simule requisições HTTP.
- Não invente métricas, estatísticas ou arquivos.
- Não substitua a execução real por uma explicação teórica.
- Caso encontre restrições de conectividade, permissões ou execução, apresente os erros reais.

---

## Conclusão

Ao final deste experimento, teremos avaliado quatro capacidades do ambiente de execução do Muse:

- **Infraestrutura:** acesso ao terminal Linux e identificação dos recursos computacionais.
- **Ferramentas:** disponibilidade de linguagens, gerenciadores de pacotes e ferramentas de desenvolvimento.
- **Conectividade:** capacidade de acessar serviços externos e clonar repositórios.
- **Execução:** capacidade de executar programas Python reais, processar informações e gerar artefatos.

O objetivo não é apenas verificar se a inteligência artificial consegue escrever código, mas investigar sua capacidade de interagir com um ambiente computacional e produzir resultados reais, mensuráveis e verificáveis.