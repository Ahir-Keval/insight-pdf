FROM python:3.12-slim

# Set the working directory inside the container
WORKDIR /app

# Copy just the requirements first (this makes Docker build faster if requirements haven't changed)
COPY requirements.txt .

# Install the Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy all the rest of the backend files into the container
COPY . .

# Expose the port FastAPI uses
EXPOSE 8000

# The command to start your FastAPI server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
