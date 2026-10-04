FROM node:22-alpine AS build

WORKDIR /frontend
COPY package.json .
RUN npm install

COPY . .
ARG VITE_API_URL=http://localhost:8000/api/v1
ARG VITE_DEVICE_ID=esp32-01
ENV VITE_API_URL=$VITE_API_URL
ENV VITE_DEVICE_ID=$VITE_DEVICE_ID
RUN npm run build

FROM nginx:alpine
COPY --from=build /frontend/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
