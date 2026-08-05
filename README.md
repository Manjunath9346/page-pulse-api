# Page Pulse - Website Audit API

Built for the Digital Heroes SDE Task.

## Live URL
**[https://your-app.onrender.com](https://your-app.onrender.com)**

## Features
- Check if a website is reachable
- 5-second timeout to prevent freezing
- Caching (repeated checks are instant)
- Rate Limiting (20 requests per minute)
- Concurrent checks limited to 5
- Auto-generated API docs

## API Usage

### POST /audit
**Request:**
```json
{
  "url": "https://google.com"
}

## Screenshots

### Homepage
![Homepage](screenshots/homepage.png)

### Results
![Results](screenshots/results.png)

### API Docs
![API Docs](screenshots/docs.png)