# TechCorp SOC — image du serveur web (zéro dépendance npm, Node natif)
FROM node:24-alpine
WORKDIR /app
COPY server.js ./
COPY public ./public
ENV PORT=8080 OLLAMA_URL=http://ollama:11434 MODEL=phi35-financial
EXPOSE 8080
CMD ["node", "server.js"]
