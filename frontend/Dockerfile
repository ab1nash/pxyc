# Stage 1: Build the React application
FROM node:18-alpine as builder

WORKDIR /app

# Copy package.json and package-lock.json for dependency installation
COPY package.json package-lock.json ./

# Install dependencies using npm ci for faster, more reliable builds in CI environments
RUN npm ci

# Copy the rest of the application source code
COPY . .

# Build the production-ready static files
RUN npm run build

# Stage 2: A small Nginx server to serve the built files.
# This stage is not strictly necessary for the GCS deployment model,
# but it's a good practice for creating a self-contained artifact that can be tested or run anywhere.
FROM nginx:stable-alpine
COPY --from=builder /app/build /usr/share/nginx/html

# The default nginx entrypoint will start the server.
# The container will serve on port 80 by default.
