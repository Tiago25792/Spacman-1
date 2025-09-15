# 🚀 TipMiner Spaceman - Sistema de Coleta Automatizada

Sistema completo para coleta automatizada de resultados do jogo Spaceman no TipMiner, com interface web moderna e monitoramento em tempo real.

## 📋 Características

- **Interface Web Moderna**: Dashboard responsivo construído com React e Tailwind CSS
- **Coleta Automatizada**: Sistema de scraping usando Selenium WebDriver
- **Monitoramento em Tempo Real**: Coleta contínua com intervalos configuráveis
- **API RESTful**: Backend Flask com endpoints para controle e dados
- **Armazenamento Local**: Dados salvos em JSON e SQLite
- **Deploy Fácil**: Configurado para Vercel e outras plataformas

## 🛠️ Tecnologias

### Frontend
- React 18
- Tailwind CSS
- Shadcn/UI Components
- Lucide Icons
- Vite

### Backend
- Flask
- Selenium WebDriver
- SQLite
- Flask-CORS

## 🚀 Deploy no Vercel

### 1. Preparação do Repositório

```bash
# Clone ou faça upload do projeto para o GitHub
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/seu-usuario/tipminer-spaceman.git
git push -u origin main
```

### 2. Deploy no Vercel

1. Acesse [vercel.com](https://vercel.com) e faça login
2. Clique em "New Project"
3. Importe seu repositório do GitHub
4. Configure as seguintes variáveis:
   - **Framework Preset**: Other
   - **Root Directory**: `./`
   - **Build Command**: `pip install -r requirements.txt`
   - **Output Directory**: `src/static`

### 3. Configuração de Variáveis de Ambiente

No painel do Vercel, adicione as seguintes variáveis de ambiente:

```
PYTHON_VERSION=3.11
```

## 🔧 Instalação Local

### Pré-requisitos

- Python 3.11+
- Node.js 18+
- Google Chrome ou Chromium
- Git

### 1. Clone o Repositório

```bash
git clone https://github.com/seu-usuario/tipminer-spaceman.git
cd tipminer-spaceman
```

### 2. Configuração do Backend

```bash
# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Instalar dependências
pip install -r requirements.txt
```

### 3. Configuração do Frontend (Desenvolvimento)

```bash
cd frontend
npm install
npm run dev
```

### 4. Executar o Sistema

```bash
# Iniciar o backend
python src/main.py
```

O sistema estará disponível em `http://localhost:5000`

## 📡 API Endpoints

### Coleta de Dados
- `GET /api/spaceman/health` - Health check da API
- `GET /api/spaceman/collect` - Coleta dados uma única vez
- `GET /api/spaceman/results/latest?limit=50` - Últimos resultados

### Monitoramento
- `POST /api/spaceman/monitor/start` - Inicia monitoramento
- `POST /api/spaceman/monitor/stop` - Para monitoramento
- `GET /api/spaceman/monitor/status` - Status do monitor

## 🎮 Como Usar

1. **Coleta Manual**: Clique em "Coletar Agora" para buscar dados imediatamente
2. **Monitoramento Automático**: Use "Iniciar Monitor" para coleta contínua
3. **Visualização**: Acompanhe estatísticas e resultados em tempo real
4. **Controle**: Pare/inicie o monitoramento conforme necessário

## 📊 Dados Coletados

- **Multiplicador**: Valor do multiplicador de cada rodada
- **Horário**: Timestamp de quando a rodada ocorreu
- **Sequência**: Número sequencial da rodada
- **Estatísticas**: Médias, máximos e totais calculados

## ⚙️ Configurações

### Intervalo de Monitoramento
O intervalo padrão é de 60 segundos, mas pode ser configurado via API:

```javascript
fetch('/api/spaceman/monitor/start', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ interval: 30 }) // 30 segundos
})
```

### Selenium WebDriver
O sistema usa o webdriver-manager para gerenciar automaticamente o ChromeDriver compatível com sua versão do Chrome.

## 🔒 Considerações de Segurança

- Use apenas para fins educacionais
- Respeite os termos de uso do TipMiner
- Não abuse da frequência de requisições
- Mantenha suas credenciais seguras

## 🐛 Solução de Problemas

### Chrome/ChromeDriver
Se houver problemas com o WebDriver:

```bash
# Limpar cache do webdriver-manager
rm -rf ~/.wdm

# Reinstalar dependências
pip install --upgrade selenium webdriver-manager
```

### Problemas de CORS
Certifique-se de que o Flask-CORS está configurado corretamente no `main.py`.

### Deploy no Vercel
- Verifique se todas as dependências estão no `requirements.txt`
- Confirme que os arquivos estáticos estão no diretório correto
- Monitore os logs de build no painel do Vercel

## 📝 Licença

Este projeto é para fins educacionais. Use com responsabilidade e respeite os termos de uso das plataformas envolvidas.

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abra um Pull Request

## 📞 Suporte

Para dúvidas ou problemas:
- Abra uma issue no GitHub
- Verifique a documentação da API
- Consulte os logs do sistema

---

**Desenvolvido para fins educacionais** 🎓

