FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install --omit=dev --no-audit --no-fund
COPY server.js ./
COPY public ./public
COPY source ./source
COPY corpus-manifest ./corpus-manifest
ENV NODE_ENV=production PORT=8080
EXPOSE 8080
CMD ["node", "server.js"]
