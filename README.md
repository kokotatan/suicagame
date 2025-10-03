# 🍉 Suika Game Clone - Pyodide版

A falling-ball puzzle game inspired by Suika Game, built with Python, pygame, and pymunk physics engine, running in the browser using Pyodide.

## 🎮 Features

- **🌐 Web-based**: Runs entirely in the browser using Pyodide
- **⚡ Physics-based gameplay**: Realistic ball physics with gravity and collisions
- **🔄 Ball merging system**: Same-size balls merge into larger ones when they collide
- **📊 Progressive scoring**: Higher scores for larger ball merges
- **💥 Game over detection**: Game ends when balls overflow above the box
- **🎯 Smooth controls**: Keyboard and mouse support for dropper movement
- **🎨 Visual feedback**: Color-coded balls and clear UI elements

## 🚀 Live Demo

[Play the game here!](https://your-vercel-app.vercel.app)

## 🎯 How to Play

1. **Controls**:
   - **←/→ or A/D**: Move the dropper left/right
   - **SPACE or Left Click**: Drop a ball
   - **R**: Restart game (when game over)

2. **Objective**:
   - Drop balls into the box
   - When two balls of the same size collide, they merge into a larger ball
   - Try to get the highest score possible before balls overflow the box!

## 🎲 Game Mechanics

- **Ball Sizes**: 10 different sizes from small to large
- **Merging**: Only balls of identical size can merge
- **Scoring**: Points awarded based on ball size (exponential scoring)
- **Physics**: Realistic gravity, friction, and collision detection using pymunk
- **Game Over**: Triggered when any ball rises above the top of the box

## 🛠️ Technical Details

- **🌐 Web Technology**: Pyodide (Python in the browser)
- **⚙️ Physics Engine**: Pymunk for realistic physics simulation
- **🎨 Rendering**: Pygame for graphics and input handling
- **🏗️ Architecture**: Object-oriented design with clean separation of concerns
- **⚡ Performance**: Fixed timestep physics for stable simulation

## 🚀 Deployment

This project is configured for Vercel deployment:

1. **Push to GitHub**:
   ```bash
   git add .
   git commit -m "Initial commit"
   git push origin main
   ```

2. **Deploy on Vercel**:
   - Connect your GitHub repository to Vercel
   - Vercel will automatically detect the static site configuration
   - The game will be available at your Vercel URL

## 📁 Project Structure

```
suika-game/
├── index.html          # Main HTML file with Pyodide integration
├── suika_game.py       # Python game code
├── vercel.json         # Vercel deployment configuration
├── package.json        # Project metadata
└── README.md          # This file
```

## 🎮 Code Structure

- `SuikaGame`: Main game class handling game loop and state
- `Ball`: Individual ball physics and rendering
- `GameState`: Enum for game state management
- Physics simulation with collision detection and merging logic
- UI system with score display and game over screen

## 🌟 Features

- **Cross-platform**: Works on any device with a modern browser
- **No installation required**: Just open the URL and play
- **Real Python**: Uses actual Python code, not JavaScript translation
- **Responsive**: Adapts to different screen sizes

Enjoy playing! 🎉
