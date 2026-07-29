FROM node:20-alpine

# Set the working directory inside the container
WORKDIR /app

# Copy the package files first
COPY package*.json ./

# Install Node dependencies
RUN npm install

# Copy the rest of the frontend code
COPY . .

# Build the Next.js production app
RUN npm run build

# Expose the port Next.js uses
EXPOSE 3000

# Start the Next.js application
CMD ["npm", "start"]
