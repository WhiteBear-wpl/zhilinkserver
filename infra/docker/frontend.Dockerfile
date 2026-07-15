FROM node:20-alpine

WORKDIR /app

COPY src/frontend/package.json ./

RUN npm install

COPY src/frontend/ .

EXPOSE 5173

# --host 不带值 = 监听所有网卡 (等同 0.0.0.0)
CMD ["npm", "run", "dev", "--", "--host"]
