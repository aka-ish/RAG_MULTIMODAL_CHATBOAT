# ================================
# Frontend Dockerfile (React)
# ================================

# Base image
FROM node:18-alpine

# Set working directory inside container
WORKDIR /app

# Copy package.json first (for caching)
COPY package.json .

# Install Node dependencies
RUN npm install

# Copy all frontend files
COPY . .

# Expose port
EXPOSE 3000

# Set environment variable to avoid interactive prompts
ENV CI=false

# Run React dev server
CMD ["npm", "start"]
