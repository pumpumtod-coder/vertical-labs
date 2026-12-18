FROM node:22-alpine
WORKDIR /app
ONBUILD COPY package.json .
ONBUILD RUN npm install --omit=dev --no-audit --no-fund
ONBUILD COPY . .
CMD ["node","server.js"]
