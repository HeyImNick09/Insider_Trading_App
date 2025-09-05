# Insider Trading Dashboard

A professional-grade frontend dashboard for the Insider Trading Detection application. This dashboard provides real-time notifications, analytics, and insights for significant insider trading activities.

## Features

- **Real-time Notifications**: Receive instant alerts about significant insider trades
- **Customizable Alert Settings**: Configure notification preferences based on trade value, sectors, and companies
- **Comprehensive Analytics**: View insider trading trends by sector, company, and time period
- **Trade Explorer**: Search, filter, and analyze insider trades with advanced filtering
- **Responsive Design**: Professional UI that works on desktop and mobile devices

## Getting Started

### Prerequisites

- Node.js 14.x or higher
- npm 6.x or higher
- Backend API running (see main project README)

### Installation

1. Install dependencies:
   ```
   npm install
   ```

2. Start the development server:
   ```
   npm start
   ```

3. Build for production:
   ```
   npm run build
   ```

## Configuration

The application is configured to proxy API requests to `http://localhost:8000` by default. To change this, update the `proxy` field in `package.json`.

## Dashboard Components

### Notifications

The notifications system provides:
- Real-time alerts for significant insider trades
- Filtering by read/unread status
- Mark as read functionality
- Detailed trade information in each notification

### Alert Settings

Configure your notification preferences:
- Set minimum trade value thresholds
- Select sectors and companies of interest
- Enable/disable email notifications
- Set email frequency (immediate, daily, weekly)

### Analytics

Visualize insider trading data with:
- Sector distribution charts
- Company trading volume analysis
- Time series trends
- Top insider activity tracking

### Trades Explorer

Advanced trade exploration with:
- Comprehensive filtering options
- Sortable columns
- Detailed trade information
- Transaction type indicators

## Integration with Backend

The frontend communicates with the backend API to:
- Fetch and manage notifications
- Configure alert settings
- Retrieve analytics data
- Search and filter trades

## Technologies Used

- React 18
- Material-UI 5
- Chart.js
- Axios for API requests
- React Router for navigation
