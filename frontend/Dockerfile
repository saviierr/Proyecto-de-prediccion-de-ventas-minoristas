FROM node:20-alpine AS build

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .

ARG VITE_API_BASE_URL=http://localhost:8000
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL

RUN npm run build

FROM nginx:alpine AS runtime

COPY --from=build /app/dist /usr/share/nginx/html
# nginx:alpine sustituye ${PORT} y genera /etc/nginx/conf.d/default.conf al
# arrancar (docker-entrypoint.d/20-envsubst-on-templates.sh, incluido en la
# imagen oficial). ENV PORT=80 es el default para docker-compose.yml (WP-50);
# Render sobreescribe PORT en runtime con el puerto que asigna.
COPY nginx.conf.template /etc/nginx/templates/default.conf.template
ENV PORT=80

EXPOSE 80
