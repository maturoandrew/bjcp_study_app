# BJCP Study Guide Application

A comprehensive Python application designed to help you study for the Beer Judge Certification Program (BJCP) exam. This application provides multiple study tools to help you master beer styles and prepare for the entrance exam.

## Features

### 🔍 Search & Glossary
- **Quick Search**: Instantly search through all BJCP beer styles by name, category, or description
- **Detailed Information**: View comprehensive details for each beer style including:
  - Overall impression
  - Aroma, appearance, flavor, and mouthfeel characteristics
  - IBU, ABV, SRM, OG, and FG ranges
  - Characteristic ingredients
  - Style comparisons
  - Commercial examples
  - Historical context

### 📚 Flashcards
- **Interactive Learning**: Practice with flashcards covering all aspects of beer styles
- **Category Filtering**: Focus on specific categories (Style Identification, IBU Ranges, ABV Ranges, etc.)
- **Progress Tracking**: Monitor your learning progress with correct/incorrect counts
- **Random Selection**: Get different questions each time for comprehensive coverage

### 📝 Mini Exam
- **Variable Test Length**: Choose between 5, 10, or 20 questions
- **Multiple Choice**: Answer questions with 4 options each
- **Navigation**: Move between questions and review your answers before submitting
- **Timer**: Track your exam time to practice pacing for the real exam
- **Question Types**: Comprehensive coverage of all BJCP style aspects
- **Exam Review**: Review completed exams with questions and answers

### 📝 Exam Review
- **Post-Exam Analysis**: Automatically review questions and answers after submitting
- **Historical Review**: Browse through all previous exam attempts
- **Learning Insights**: See where you made mistakes and learn from them
- **Performance Tracking**: Monitor improvement over time

### 📊 Progress Tracking
- **Performance Statistics**: View your exam history and performance metrics
- **Score Analysis**: Track average scores, best/worst performances, and recent trends
- **Detailed Results**: Review individual exam results and question details
- **Learning Analytics**: Monitor improvement over time

### 📊 Performance Analytics
- **Overall Performance**: Track your total success rate and question count
- **Category Analysis**: See which question types you're struggling with most
- **Style Performance**: Identify specific beer styles you need to study more
- **Trend Analysis**: Monitor your improvement over the last 7 days
- **Smart Recommendations**: Focus on your weakest areas for targeted improvement

## Installation & Setup

### Prerequisites
- Python 3.7 or higher
- tkinter (usually included with Python)

### Installation Steps
1. **Clone or Download**: Get the application files
2. **Install Dependencies**: 
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the Application**:
   ```bash
   python bjcp_study_app.py
   ```

## How to Use

### Getting Started
1. Launch the application
2. The app will automatically load the BJCP styles data from `styles.json`
3. Navigate between tabs using the notebook interface

### Using the Search Feature
1. Go to the "Search & Glossary" tab
2. Type in the search box to find styles by:
   - Style name (e.g., "IPA", "Stout")
   - Category (e.g., "American Ale", "Belgian Ale")
   - Description keywords (e.g., "hoppy", "malty", "sour")
3. Click on any result to view detailed information
4. Use the scrollable details panel to read comprehensive style information

### Using Flashcards
1. Go to the "Flashcards" tab
2. Click "New Card" to get a random question
3. Read the question and think about your answer
4. Click "Show Answer" to reveal the correct answer and explanation
5. Click "Correct" or "Incorrect" to track your progress
6. Use the category filter to focus on specific topics

### Taking Mini Exams
1. Go to the "Mini Exam" tab
2. Click "Start New Exam" to begin a 20-question test
3. Read each question carefully and select your answer
4. Use "Previous" and "Next" buttons to navigate between questions
5. Review your answers before submitting
6. Click "Submit Exam" when finished
7. View your results and score

### Tracking Progress
1. Go to the "Progress" tab
2. View your overall statistics and exam history
3. Click "Refresh Data" to update the display
4. Analyze your performance trends and areas for improvement

## Question Types

The application generates questions from the BJCP styles data, including:

- **Style Identification**: Match descriptions to style names
- **IBU Ranges**: Identify correct International Bitterness Unit ranges
- **ABV Ranges**: Match alcohol by volume ranges to styles
- **SRM Ranges**: Identify Standard Reference Method (color) ranges
- **Category Classification**: Match styles to their BJCP categories
- **Ingredients**: Identify styles based on characteristic ingredients
- **Appearance**: Match visual characteristics to styles
- **Aroma**: Match aroma profiles to styles
- **Mouthfeel**: Match texture and body characteristics to styles
- **Color**: Identify primary colors of beer styles
- **Carbonation**: Determine typical carbonation levels
- **Serving Temperature**: Identify appropriate serving temperatures
- **Fermentation Type**: Distinguish between ale and lager fermentation
- **True/False**: Quick knowledge checks on style characteristics

## Data Source

The application uses the comprehensive BJCP styles data from `styles.json`, which includes:
- 100+ beer styles with detailed descriptions
- Technical specifications (IBU, ABV, SRM, OG, FG ranges)
- Sensory characteristics (aroma, appearance, flavor, mouthfeel)
- Historical context and commercial examples
- Style comparisons and characteristic ingredients

## Tips for Effective Study

1. **Start with Search**: Use the search feature to familiarize yourself with different styles
2. **Practice with Flashcards**: Use flashcards regularly to reinforce your knowledge
3. **Take Regular Exams**: Practice with mini exams to test your understanding
4. **Review Mistakes**: Pay attention to questions you get wrong and study those areas
5. **Use Category Filters**: Focus on specific categories to build expertise systematically
6. **Track Progress**: Monitor your improvement over time to stay motivated

## Exam Preparation Strategy

- **Beginner**: Start with the search feature and flashcards to build foundational knowledge
- **Intermediate**: Take regular mini exams to identify weak areas
- **Advanced**: Use category filters to focus on challenging topics
- **Final Review**: Take multiple exams to build confidence and improve timing

## Technical Details

- **Database**: SQLite database for storing exam results and progress
- **GUI**: Tkinter-based interface for cross-platform compatibility
- **Data Processing**: Automatic question generation from BJCP styles data
- **Progress Tracking**: Persistent storage of learning progress and exam results

## Troubleshooting

- **App won't start**: Ensure Python 3.7+ is installed and tkinter is available
- **No styles loaded**: Check that `styles.json` is in the same directory as the application
- **Database errors**: The app will create a new database if needed
- **Performance issues**: Close other applications to free up system resources

## Contributing

Feel free to contribute improvements, bug fixes, or additional features to make this study tool even better for the BJCP community.

## License

This application is provided as-is for educational purposes. The BJCP styles data is used in accordance with BJCP guidelines for educational use.

---

**Good luck with your BJCP studies!** 🍺📚 