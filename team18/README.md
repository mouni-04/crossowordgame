# Crossword Game - Hackathon 2026

A classic crossword puzzle game built with React.js frontend and Python Django backend, following the Hackathon 2026 style guide and requirements.

## 🎯 Features

### Core Game Features
- **9x9 Crossword Grid**: Classic crossword puzzle layout
- **Across & Down Clues**: Numbered clues for horizontal and vertical words
- **Real-time Validation**: Instant feedback on word completion
- **Pencil Mode**: Tentative answers that don't count as final submissions
- **Timer System**: Configurable countdown timer with time bonus scoring
- **Active Highlighting**: Selected word highlighting for better UX
- **Interlocking Letters**: Proper crossword validation for intersecting words

### Scoring System
- +1 point for each correctly completed word
- +0.1 points for every second remaining upon completion
- No negative marking
- Final score calculation with time bonus

### User Interface
- **Responsive Design**: Works on desktop, tablet, and mobile
- **Style Guide Compliance**: Follows Hackathon 2026 design specifications
- **Intuitive Navigation**: Easy-to-use interface with clear visual feedback
- **Accessibility**: Keyboard navigation and screen reader support

### Social Features
- **Leaderboard**: Global rankings with team and individual scores
- **Share Feature**: Share completion patterns without revealing answers
- **Team Integration**: Multi-member team support with individual tracking

### Technical Features
- **REST API**: Complete backend API following REST principles
- **Database Integration**: MySQL with proper relational data structure
- **Session Management**: Secure user authentication and game state tracking
- **Real-time Updates**: Auto-save and state synchronization
- **Error Handling**: Graceful error handling and user feedback

## 🛠 Technology Stack

### Frontend
- **React.js 19.2.0**: Modern React with hooks and functional components
- **React Router DOM**: Client-side routing
- **Vite**: Fast build tool and development server
- **CSS3**: Custom styles following the style guide

### Backend
- **Python Django 5.2.3**: Robust web framework
- **Django REST Framework**: API development
- **MySQL**: Relational database
- **JWT Authentication**: Secure token-based authentication

## 📋 Prerequisites

- **Node.js** (v16 or higher)
- **Python** (v3.8 or higher)
- **MySQL** (v8.0 or higher)
- **Git**

## 🚀 Quick Setup

### Option 1: Automated Setup (Recommended)

**Windows:**
```bash
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

### Option 2: Manual Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd team18
   ```

2. **Backend Setup**
   ```bash
   cd backend
   pip install -r requirements.txt
   python manage.py makemigrations
   python manage.py migrate
   python manage.py populate_crosswords
   ```

3. **Frontend Setup**
   ```bash
   cd ../frontend
   npm install
   ```

## 🏃‍♂️ Running the Application

### Start Backend Server
```bash
cd backend
python manage.py runserver
```
Backend will run on: http://localhost:8000

### Start Frontend Development Server
```bash
cd frontend
npm run dev
```
Frontend will run on: http://localhost:5173

## 🎮 How to Play

1. **Login**: Use your team credentials to access the game
2. **Start Game**: Click "Start Playing" from the landing page
3. **Fill the Grid**: 
   - Click on cells to select them
   - Type letters to fill cells
   - Use Tab/Arrow keys for navigation
4. **Use Clues**: Click on clues to jump to corresponding words
5. **Pencil Mode**: Toggle pencil mode for tentative answers
6. **Check Words**: Use "Check Word" to validate your answers
7. **Complete**: Finish the puzzle or use "Complete Game" when done
8. **Share**: Share your results without revealing answers

## 📊 Scoring Rules

- **Word Completion**: +1 point per correctly completed word
- **Time Bonus**: +0.1 points per second remaining
- **No Penalties**: No negative marking for incorrect answers
- **Final Score**: Base score + time bonus

## 🏆 Leaderboard

- Global rankings by final score
- Tie-breaking by completion time
- Team and individual player tracking
- Real-time updates

## 🔧 API Endpoints

### Authentication
- `POST /api/login` - User login
- `POST /api/logout` - User logout
- `GET /api/me` - Get current user info

### Game Management
- `GET /api/crossword/grids` - Get available grids
- `POST /api/crossword/start` - Start new game
- `GET /api/crossword/state` - Get game state
- `POST /api/crossword/update` - Update game (cells, check words)
- `POST /api/crossword/complete` - Complete game
- `GET /api/crossword/leaderboard` - Get leaderboard
- `POST /api/crossword/share` - Generate share data

## 📁 Project Structure

```
team18/
├── backend/
│   ├── hackathon/
│   │   ├── models.py          # Database models
│   │   ├── views.py           # API views
│   │   ├── urls.py            # URL routing
│   │   └── management/
│   │       └── commands/
│   │           └── populate_crosswords.py
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── pages/            # Page components
│   │   ├── api/              # API services
│   │   ├── auth/             # Authentication
│   │   └── styles/           # CSS styles
│   ├── package.json
│   └── vite.config.js
├── setup.bat                 # Windows setup script
├── setup.sh                  # Linux/Mac setup script
└── README.md
```

## 🎨 Style Guide Compliance

The application strictly follows the Hackathon 2026 Style Guide:

### Colors
- **Primary**: #3377FF (Main blue)
- **Secondary**: #2659BF (Darker blue)
- **Success**: #06C270 (Green)
- **Warning**: #FFCC00 (Yellow)
- **Error**: #FF3B3B (Red)

### Typography
- **Headings**: Inter font family (Bold)
- **Body Text**: Mulish font family (Regular/Semibold)
- **Proper hierarchy**: Display, Heading, Body, Label sizes

### Components
- **Buttons**: Primary, Secondary, Ghost variants
- **Grid System**: Responsive 12-column layout
- **Spacing**: 8px base unit system
- **Icons**: Outline style icons

## 🧪 Testing

### Backend Testing
```bash
cd backend
python manage.py test
```

### Frontend Testing
```bash
cd frontend
npm run test
```

## 🔒 Security Features

- JWT-based authentication
- CORS protection
- Input validation and sanitization
- SQL injection prevention
- XSS protection

## 📱 Responsive Design

- **Desktop**: Full-featured layout with side-by-side grid and clues
- **Tablet**: Stacked layout with optimized touch interactions
- **Mobile**: Compact design with collapsible sections

## 🚀 Deployment

### Backend Deployment
1. Set up production database
2. Configure environment variables
3. Run migrations
4. Collect static files
5. Deploy to server (Heroku, AWS, etc.)

### Frontend Deployment
1. Build production bundle: `npm run build`
2. Deploy to CDN or static hosting (Netlify, Vercel, etc.)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is developed for Hackathon 2026 evaluation purposes.

## 🆘 Troubleshooting

### Common Issues

1. **Database Connection Error**
   - Check MySQL is running
   - Verify database credentials in `.env`

2. **Module Not Found Error**
   - Ensure virtual environment is activated
   - Run `pip install -r requirements.txt`

3. **Frontend Build Issues**
   - Clear node_modules: `rm -rf node_modules && npm install`
   - Check Node.js version compatibility

4. **CORS Issues**
   - Verify frontend URL in Django CORS settings
   - Check API endpoint URLs

### Support

For technical issues or questions, please refer to the project documentation or contact the development team.

---

**Team 18 - Hackathon 2026**  
*Building the future of crossword gaming* 🧩
backend:python manage.py runserver
frontend: npm run dev