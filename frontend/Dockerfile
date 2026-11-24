FROM nginx:1.28-alpine
COPY infra/nginx.conf /etc/nginx/conf.d/default.conf
COPY frontend /usr/share/nginx/html
RUN rm /usr/share/nginx/html/Dockerfile
EXPOSE 8080
