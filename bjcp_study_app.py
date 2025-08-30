import tkinter as tk
from tkinter import ttk, messagebox
import json
import random
import sqlite3
from datetime import datetime
import re

class BJCPStudyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BJCP Study Guide")
        self.root.geometry("1200x800")
        self.root.configure(bg='#2c3e50')
        
        try:
            # Load styles data
            self.load_styles_data()
            
            # Initialize database
            self.init_database()
            
            # Create question database
            self.create_question_database()
            
            # Create GUI
            self.create_gui()
            
        except Exception as e:
            messagebox.showerror("Initialization Error", 
                               f"Error initializing application:\n{str(e)}\n\n"
                               "Please check that styles.json is valid and try again.")
            root.destroy()
            raise
    
    def load_styles_data(self):
        """Load BJCP styles data from JSON file"""
        try:
            with open('styles.json', 'r', encoding='utf-8') as f:
                self.styles_data = json.load(f)
            print(f"Loaded {len(self.styles_data)} beer styles")
        except Exception as e:
            print(f"Error loading styles data: {e}")
            self.styles_data = []
    
    def init_database(self):
        """Initialize SQLite database for storing exam results"""
        self.conn = sqlite3.connect('bjcp_study_app.db')
        self.cursor = self.conn.cursor()
        
        # Create tables
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS exam_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                score INTEGER,
                total_questions INTEGER,
                time_taken INTEGER,
                questions TEXT
            )
        ''')
        
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS flashcard_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                style_name TEXT,
                correct_count INTEGER,
                incorrect_count INTEGER,
                last_reviewed TEXT
            )
        ''')
        
        # New table for question-level performance tracking
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS question_performance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_hash TEXT UNIQUE,
                category TEXT,
                style TEXT,
                correct_count INTEGER DEFAULT 0,
                incorrect_count INTEGER DEFAULT 0,
                last_answered TEXT,
                difficulty_score REAL DEFAULT 1.0
            )
        ''')
        
        self.conn.commit()
    
    def create_question_database(self):
        """Create a comprehensive database of questions based on styles data"""
        self.questions = []
        
        for style in self.styles_data:
            # Question 1: Style identification
            self.questions.append({
                'question': f"Which BJCP style is described as: '{style['overallimpression']}'?",
                'correct_answer': style['name'],
                'options': self.get_random_style_names(style['name'], 4),
                'category': 'Style Identification',
                'style': style['name']
            })
            
            # Question 2: IBU range - only if valid values exist
            if (style.get('ibumin') and style.get('ibumax') and 
                style['ibumin'].strip() and style['ibumax'].strip() and
                style['ibumin'] != '-' and style['ibumax'] != '-'):
                try:
                    # Validate that the values are actually numbers
                    int(style['ibumin'])
                    int(style['ibumax'])
                    self.questions.append({
                        'question': f"What is the IBU range for {style['name']}?",
                        'correct_answer': f"{style['ibumin']}-{style['ibumax']}",
                        'options': self.generate_ibu_options(style['ibumin'], style['ibumax']),
                        'category': 'IBU Ranges',
                        'style': style['name']
                    })
                except (ValueError, TypeError):
                    # Skip this question if values are invalid
                    pass
            
            # Question 3: ABV range - only if valid values exist
            if (style.get('abvmin') and style.get('abvmax') and 
                style['abvmin'].strip() and style['abvmax'].strip() and
                style['abvmin'] != '-' and style['abvmax'] != '-'):
                try:
                    # Validate that the values are actually numbers
                    float(style['abvmin'])
                    float(style['abvmax'])
                    self.questions.append({
                        'question': f"What is the ABV range for {style['name']}?",
                        'correct_answer': f"{style['abvmin']}%-{style['abvmax']}%",
                        'options': self.generate_abv_options(style['abvmin'], style['abvmax']),
                        'category': 'ABV Ranges',
                        'style': style['name']
                    })
                except (ValueError, TypeError):
                    # Skip this question if values are invalid
                    pass
            
            # Question 4: SRM range - only if valid values exist
            if (style.get('srmmin') and style.get('srmmax') and 
                style['srmmin'].strip() and style['srmmax'].strip() and
                style['srmmin'] != '-' and style['srmmax'] != '-'):
                try:
                    # Validate that the values are actually numbers
                    int(style['srmmin'])
                    int(style['srmmax'])
                    self.questions.append({
                        'question': f"What is the SRM range for {style['name']}?",
                        'correct_answer': f"{style['srmmin']}-{style['srmmax']}",
                        'options': self.generate_srm_options(style['srmmin'], style['srmmax']),
                        'category': 'SRM Ranges',
                        'style': style['name']
                    })
                except (ValueError, TypeError):
                    # Skip this question if values are invalid
                    pass
            
            # Question 5: Category identification
            self.questions.append({
                'question': f"Which BJCP category does {style['name']} belong to?",
                'correct_answer': style['category'],
                'options': self.get_random_categories(style['category'], 4),
                'category': 'Category Classification',
                'style': style['name']
            })
            
            # Question 6: Characteristic ingredients
            if (style.get('characteristicingredients') and 
                style['characteristicingredients'] != '-' and
                len(style['characteristicingredients'].strip()) > 10):
                self.questions.append({
                    'question': f"Which style typically uses these ingredients: '{style['characteristicingredients']}'?",
                    'correct_answer': style['name'],
                    'options': self.get_random_style_names(style['name'], 4),
                    'category': 'Ingredients',
                    'style': style['name']
                })
            
            # Question 7: Appearance characteristics
            if (style.get('appearance') and 
                style['appearance'] != '-' and
                len(style['appearance'].strip()) > 20):
                self.questions.append({
                    'question': f"Which style has this appearance: '{style['appearance']}'?",
                    'correct_answer': style['name'],
                    'options': self.get_random_style_names(style['name'], 4),
                    'category': 'Appearance',
                    'style': style['name']
                })
            
            # Question 8: Aroma characteristics
            if (style.get('aroma') and 
                style['aroma'] != '-' and
                len(style['aroma'].strip()) > 20):
                self.questions.append({
                    'question': f"Which style has this aroma profile: '{style['aroma']}'?",
                    'correct_answer': style['name'],
                    'options': self.get_random_style_names(style['name'], 4),
                    'category': 'Aroma',
                    'style': style['name']
                })
            
            # Question 9: Mouthfeel characteristics
            if (style.get('mouthfeel') and 
                style['mouthfeel'] != '-' and
                len(style['mouthfeel'].strip()) > 20):
                self.questions.append({
                    'question': f"Which style has this mouthfeel: '{style['mouthfeel']}'?",
                    'correct_answer': style['name'],
                    'options': self.get_random_style_names(style['name'], 4),
                    'category': 'Mouthfeel',
                    'style': style['name']
                })
            
            # Question 10: Color description (removed style number questions)
            if (style.get('appearance') and 
                style['appearance'] != '-' and
                len(style['appearance'].strip()) > 20):
                # Extract color information
                appearance = style['appearance'].lower()
                color = self.extract_color_from_appearance(appearance)
                
                if color:
                    options = self.generate_color_options(color)
                    if len(options) == 4:
                        self.questions.append({
                            'question': f"What is the primary color of {style['name']}?",
                            'correct_answer': color,
                            'options': options,
                            'category': 'Color',
                            'style': style['name']
                        })
            
            # Question 11: Carbonation level
            if (style.get('mouthfeel') and 
                style['mouthfeel'] != '-' and
                len(style['mouthfeel'].strip()) > 20):
                mouthfeel = style['mouthfeel'].lower()
                carbonation = self.extract_carbonation_level(mouthfeel)
                
                if carbonation:
                    options = self.generate_carbonation_options(carbonation)
                    if len(options) == 4:
                        self.questions.append({
                            'question': f"What is the typical carbonation level for {style['name']}?",
                            'correct_answer': carbonation,
                            'options': options,
                            'category': 'Carbonation',
                            'style': style['name']
                        })
        
        # Add comparison questions
        self.add_comparison_questions()
        
        # Add true/false questions
        self.add_true_false_questions()
        
        # Validate all questions have exactly 4 options
        self.validate_question_options()
        
        print(f"Created {len(self.questions)} questions")
    
    def get_random_style_names(self, correct_name, count):
        """Get random style names for multiple choice options"""
        all_names = [style['name'] for style in self.styles_data if style['name'] != correct_name]
        options = [correct_name] + random.sample(all_names, count - 1)
        random.shuffle(options)
        return options
    
    def get_random_categories(self, correct_category, count):
        """Get random categories for multiple choice options"""
        all_categories = list(set([style['category'] for style in self.styles_data if style['category'] != correct_category]))
        options = [correct_category] + random.sample(all_categories, count - 1)
        random.shuffle(options)
        return options
    
    def generate_ibu_options(self, min_val, max_val):
        """Generate IBU options with distractors"""
        correct = f"{min_val}-{max_val}"
        options = [correct]
        
        # Generate similar but incorrect ranges
        ranges = [
            f"{int(min_val)-5}-{int(max_val)-5}",
            f"{int(min_val)+5}-{int(max_val)+5}",
            f"{int(min_val)-10}-{int(max_val)-10}"
        ]
        
        for r in ranges:
            if r != correct and int(r.split('-')[0]) > 0:
                options.append(r)
        
        # Fill with random ranges if needed
        while len(options) < 4:
            random_min = random.randint(5, 100)
            random_max = random_min + random.randint(5, 20)
            new_range = f"{random_min}-{random_max}"
            if new_range not in options:
                options.append(new_range)
        
        random.shuffle(options)
        return options[:4]
    
    def generate_abv_options(self, min_val, max_val):
        """Generate ABV options with distractors"""
        correct = f"{min_val}%-{max_val}%"
        options = [correct]
        
        # Generate similar but incorrect ranges
        ranges = [
            f"{float(min_val)-0.5}%-{float(max_val)-0.5}%",
            f"{float(min_val)+0.5}%-{float(max_val)+0.5}%",
            f"{float(min_val)-1.0}%-{float(max_val)-1.0}%"
        ]
        
        for r in ranges:
            if r != correct and float(r.split('%')[0]) > 0:
                options.append(r)
        
        # Fill with random ranges if needed
        while len(options) < 4:
            random_min = round(random.uniform(3.0, 12.0), 1)
            random_max = random_min + round(random.uniform(0.5, 2.0), 1)
            new_range = f"{random_min}%-{random_max}%"
            if new_range not in options:
                options.append(new_range)
        
        random.shuffle(options)
        return options[:4]
    
    def generate_srm_options(self, min_val, max_val):
        """Generate SRM options with distractors"""
        correct = f"{min_val}-{max_val}"
        options = [correct]
        
        # Generate similar but incorrect ranges
        ranges = [
            f"{int(min_val)-2}-{int(max_val)-2}",
            f"{int(min_val)+2}-{int(max_val)+2}",
            f"{int(min_val)-5}-{int(max_val)-5}"
        ]
        
        for r in ranges:
            if r != correct and int(r.split('-')[0]) > 0:
                options.append(r)
        
        # Fill with random ranges if needed
        while len(options) < 4:
            random_min = random.randint(2, 40)
            random_max = random_min + random.randint(2, 8)
            new_range = f"{random_min}-{random_max}"
            if new_range not in options:
                options.append(new_range)
        
        random.shuffle(options)
        return options[:4]
    
    def add_comparison_questions(self):
        """Add single-style focused questions for better flashcard learning"""
        for style in self.styles_data:
            # Question: What is the primary grain used?
            if (style.get('characteristicingredients') and 
                style['characteristicingredients'] != '-' and
                len(style['characteristicingredients'].strip()) > 10):
                
                ingredients = style['characteristicingredients'].lower()
                primary_grain = self.extract_primary_grain(ingredients)
                
                if primary_grain:
                    # Create question about the primary grain
                    options = self.generate_grain_options(primary_grain)
                    if len(options) == 4:
                        self.questions.append({
                            'question': f"What is the primary grain used in {style['name']}?",
                            'correct_answer': primary_grain,
                            'options': options,
                            'category': 'Ingredients',
                            'style': style['name']
                        })
            
            # Question: What is the typical serving temperature?
            serving_temp = self.get_serving_temperature(style)
            if serving_temp:
                options = self.generate_temperature_options(serving_temp)
                if len(options) == 4:
                    self.questions.append({
                        'question': f"What is the typical serving temperature for {style['name']}?",
                        'correct_answer': serving_temp,
                        'options': options,
                        'category': 'Serving',
                        'style': style['name']
                    })
            
            # Question: What type of fermentation?
            fermentation_type = self.get_fermentation_type(style)
            if fermentation_type:
                options = self.generate_fermentation_options(fermentation_type)
                if len(options) == 4:
                    self.questions.append({
                        'question': f"What type of fermentation is used for {style['name']}?",
                        'correct_answer': fermentation_type,
                        'options': options,
                        'category': 'Fermentation',
                        'style': style['name']
                    })
    
    def extract_primary_grain(self, ingredients_text):
        """Extract the primary grain from ingredients text"""
        grains = ['barley', 'wheat', 'rye', 'oats', 'corn', 'rice', 'sorghum', 'millet']
        
        for grain in grains:
            if grain in ingredients_text:
                return grain.title()
        
        return None
    
    def generate_grain_options(self, correct_grain):
        """Generate grain options for multiple choice"""
        all_grains = ['Barley', 'Wheat', 'Rye', 'Oats', 'Corn', 'Rice', 'Sorghum', 'Millet']
        other_grains = [g for g in all_grains if g != correct_grain]
        
        if len(other_grains) >= 3:
            options = [correct_grain] + random.sample(other_grains, 3)
            random.shuffle(options)
            return options
        else:
            return [correct_grain, 'Barley', 'Wheat', 'Rye']
    
    def get_serving_temperature(self, style):
        """Determine typical serving temperature based on style characteristics"""
        # This is a simplified approach - in reality, serving temps vary
        if 'lager' in style.get('category', '').lower():
            return "Cold (35-45°F)"
        elif 'ale' in style.get('category', '').lower():
            return "Cool (45-55°F)"
        elif 'stout' in style.get('name', '').lower() or 'porter' in style.get('name', '').lower():
            return "Cool (50-60°F)"
        else:
            return "Cool (45-55°F)"
    
    def generate_temperature_options(self, correct_temp):
        """Generate temperature options for multiple choice"""
        all_temps = ["Cold (35-45°F)", "Cool (45-55°F)", "Cool (50-60°F)", "Room Temperature (65-75°F)"]
        other_temps = [t for t in all_temps if t != correct_temp]
        
        if len(other_temps) >= 3:
            options = [correct_temp] + random.sample(other_temps, 3)
            random.shuffle(options)
            return options
        else:
            return [correct_temp, "Cold (35-45°F)", "Cool (45-55°F)", "Room Temperature (65-75°F)"]
    
    def get_fermentation_type(self, style):
        """Determine fermentation type based on style characteristics"""
        if 'lager' in style.get('category', '').lower() or 'lager' in style.get('name', '').lower():
            return "Bottom-fermented (Lager)"
        else:
            return "Top-fermented (Ale)"
    
    def generate_fermentation_options(self, correct_type):
        """Generate fermentation options for multiple choice"""
        all_types = ["Top-fermented (Ale)", "Bottom-fermented (Lager)", "Mixed fermentation", "Spontaneous fermentation"]
        other_types = [t for t in all_types if t != correct_type]
        
        if len(other_types) >= 3:
            options = [correct_type] + random.sample(other_types, 3)
            random.shuffle(options)
            return options
        else:
            return [correct_type, "Top-fermented (Ale)", "Bottom-fermented (Lager)", "Mixed fermentation"]
    
    def extract_color_from_appearance(self, appearance_text):
        """Extract color information from appearance text"""
        colors = {
            'pale': 'Pale',
            'straw': 'Straw',
            'golden': 'Golden',
            'amber': 'Amber',
            'copper': 'Copper',
            'brown': 'Brown',
            'dark': 'Dark',
            'black': 'Black',
            'red': 'Red',
            'yellow': 'Yellow'
        }
        
        for color_key, color_name in colors.items():
            if color_key in appearance_text:
                return color_name
        
        return None
    
    def generate_color_options(self, correct_color):
        """Generate color options for multiple choice"""
        all_colors = ['Pale', 'Straw', 'Golden', 'Amber', 'Copper', 'Brown', 'Dark', 'Black', 'Red', 'Yellow']
        other_colors = [c for c in all_colors if c != correct_color]
        
        if len(other_colors) >= 3:
            options = [correct_color] + random.sample(other_colors, 3)
            random.shuffle(options)
            return options
        else:
            return [correct_color, 'Pale', 'Amber', 'Brown']
    
    def extract_carbonation_level(self, mouthfeel_text):
        """Extract carbonation level from mouthfeel text"""
        if 'high' in mouthfeel_text and 'carbonation' in mouthfeel_text:
            return "High"
        elif 'low' in mouthfeel_text and 'carbonation' in mouthfeel_text:
            return "Low"
        elif 'medium' in mouthfeel_text and 'carbonation' in mouthfeel_text:
            return "Medium"
        elif 'effervescent' in mouthfeel_text:
            return "High"
        elif 'still' in mouthfeel_text:
            return "Low"
        else:
            return "Medium"  # Default
    
    def generate_carbonation_options(self, correct_level):
        """Generate carbonation options for multiple choice"""
        all_levels = ['Low', 'Medium', 'High']
        other_levels = [l for l in all_levels if l != correct_level]
        
        if len(other_levels) >= 2:
            options = [correct_level] + other_levels + ['Variable']
            random.shuffle(options)
            return options
        else:
            return [correct_level, 'Low', 'Medium', 'High']
    
    def add_true_false_questions(self):
        """Add true/false questions for flashcards"""
        for style in self.styles_data:
            # True/False: Is it a strong beer?
            if (style.get('abvmin') and style.get('abvmax') and 
                style['abvmin'].strip() and style['abvmax'].strip() and
                style['abvmin'] != '-' and style['abvmax'] != '-'):
                try:
                    abv_min = float(style['abvmin'])
                    abv_max = float(style['abvmax'])
                    is_strong = abv_min > 6.0 or abv_max > 6.0
                    self.questions.append({
                        'question': f"Is {style['name']} a strong beer (ABV > 6.0%)?",
                        'correct_answer': 'True' if is_strong else 'False',
                        'options': ['True', 'False'],
                        'category': 'True/False',
                        'style': style['name']
                    })
                except (ValueError, TypeError):
                    pass
            
            # True/False: Is it a dark beer?
            if (style.get('srmmin') and style.get('srmmax') and 
                style['srmmin'].strip() and style['srmmax'].strip() and
                style['srmmin'] != '-' and style['srmmax'] != '-'):
                try:
                    srm_min = int(style['srmmin'])
                    srm_max = int(style['srmmax'])
                    is_dark = srm_min > 20 or srm_max > 20
                    self.questions.append({
                        'question': f"Is {style['name']} a dark beer (SRM > 20)?",
                        'correct_answer': 'True' if is_dark else 'False',
                        'options': ['True', 'False'],
                        'category': 'True/False',
                        'style': style['name']
                    })
                except (ValueError, TypeError):
                    pass
            
            # True/False: Is it a high-IBU beer?
            if (style.get('ibumin') and style.get('ibumax') and 
                style['ibumin'].strip() and style['ibumax'].strip() and
                style['ibumin'] != '-' and style['ibumax'] != '-'):
                try:
                    ibu_min = int(style['ibumin'])
                    ibu_max = int(style['ibumax'])
                    is_high_ibu = ibu_min > 50 or ibu_max > 50
                    self.questions.append({
                        'question': f"Is {style['name']} a high-IBU beer (IBU > 50)?",
                        'correct_answer': 'True' if is_high_ibu else 'False',
                        'options': ['True', 'False'],
                        'category': 'True/False',
                        'style': style['name']
                    })
                except (ValueError, TypeError):
                    pass
    
    def validate_question_options(self):
        """Ensure all questions have exactly 4 options"""
        valid_questions = []
        
        for question in self.questions:
            if len(question['options']) == 4:
                valid_questions.append(question)
            elif len(question['options']) < 4:
                # Add more options if we have fewer than 4
                if question['category'] == 'True/False':
                    # True/False questions should stay as 2 options
                    valid_questions.append(question)
                else:
                    # For other questions, try to add more options
                    current_options = question['options']
                    if 'style' in question:
                        # Get more style names
                        all_styles = [s['name'] for s in self.styles_data 
                                    if s['name'] not in current_options]
                        if len(all_styles) >= (4 - len(current_options)):
                            additional = random.sample(all_styles, 4 - len(current_options))
                            question['options'] = current_options + additional
                            random.shuffle(question['options'])
                            valid_questions.append(question)
                        else:
                            # Skip this question if we can't get enough options
                            continue
                    else:
                        # Skip questions we can't fix
                        continue
            else:
                # If we have more than 4 options, truncate to 4
                question['options'] = question['options'][:4]
                valid_questions.append(question)
        
        self.questions = valid_questions
        print(f"Validated {len(self.questions)} questions with proper options")
    
    def create_gui(self):
        """Create the main GUI interface"""
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_search_tab()
        self.create_flashcards_tab()
        self.create_exam_tab()
        self.create_exam_review_tab()
        self.create_performance_tab()
        self.create_progress_tab()
        
        # Style the notebook
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('TNotebook.Tab', padding=[20, 10])
    
    def create_search_tab(self):
        """Create the search/glossary tab"""
        search_frame = ttk.Frame(self.notebook)
        self.notebook.add(search_frame, text="🔍 Search & Glossary")
        
        # Search section
        search_label = ttk.Label(search_frame, text="Search Beer Styles:", font=('Arial', 14, 'bold'))
        search_label.pack(pady=10)
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search_change)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, font=('Arial', 12), width=50)
        search_entry.pack(pady=5)
        
        # Results listbox
        results_frame = ttk.Frame(search_frame)
        results_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.results_listbox = tk.Listbox(results_frame, font=('Arial', 11), height=15)
        self.results_listbox.pack(side='left', fill='both', expand=True)
        
        scrollbar = ttk.Scrollbar(results_frame, orient='vertical', command=self.results_listbox.yview)
        scrollbar.pack(side='right', fill='y')
        self.results_listbox.config(yscrollcommand=scrollbar.set)
        
        # Bind selection event
        self.results_listbox.bind('<<ListboxSelect>>', self.on_style_select)
        
        # Style details
        details_frame = ttk.LabelFrame(search_frame, text="Style Details", padding=10)
        details_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.details_text = tk.Text(details_frame, wrap='word', height=15, font=('Arial', 10))
        self.details_text.pack(fill='both', expand=True)
        
        # Initialize with all styles
        self.update_search_results("")
    
    def create_flashcards_tab(self):
        """Create the flashcards tab"""
        flashcard_frame = ttk.Frame(self.notebook)
        self.notebook.add(flashcard_frame, text="📚 Flashcards")
        
        # Control panel
        control_frame = ttk.Frame(flashcard_frame)
        control_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Button(control_frame, text="New Card", command=self.new_flashcard).pack(side='left', padx=5)
        ttk.Button(control_frame, text="Show Answer", command=self.show_flashcard_answer).pack(side='left', padx=5)
        ttk.Button(control_frame, text="Correct", command=lambda: self.answer_flashcard(True)).pack(side='left', padx=5)
        ttk.Button(control_frame, text="Incorrect", command=lambda: self.answer_flashcard(False)).pack(side='left', padx=5)
        
        # Category filter
        ttk.Label(control_frame, text="Category:").pack(side='left', padx=(20, 5))
        self.category_var = tk.StringVar(value="All")
        
        # Get all unique categories from questions
        all_categories = ["All"] + sorted(list(set([q['category'] for q in self.questions])))
        
        category_combo = ttk.Combobox(control_frame, textvariable=self.category_var, 
                                     values=all_categories,
                                     state="readonly", width=20)
        category_combo.pack(side='left', padx=5)
        category_combo.bind('<<ComboboxSelected>>', self.on_category_change)
        
        # Flashcard display
        card_frame = ttk.LabelFrame(flashcard_frame, text="Flashcard", padding=20)
        card_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.card_question = tk.Text(card_frame, wrap='word', height=8, font=('Arial', 12, 'bold'))
        self.card_question.pack(fill='both', expand=True, pady=(0, 10))
        
        self.card_answer = tk.Text(card_frame, wrap='word', height=6, font=('Arial', 11))
        self.card_answer.pack(fill='both', expand=True)
        
        # Progress info
        progress_frame = ttk.Frame(flashcard_frame)
        progress_frame.pack(fill='x', padx=20, pady=5)
        
        self.progress_label = ttk.Label(progress_frame, text="Progress: 0/0 correct")
        self.progress_label.pack(side='left')
        
        # Initialize first card
        self.current_flashcard = None
        self.new_flashcard()
    
    def create_exam_tab(self):
        """Create the exam tab"""
        exam_frame = ttk.Frame(self.notebook)
        self.notebook.add(exam_frame, text="📝 Mini Exam")
        
        # Control panel
        control_frame = ttk.Frame(exam_frame)
        control_frame.pack(fill='x', padx=20, pady=10)
        
        # Test length selector
        length_frame = ttk.Frame(control_frame)
        length_frame.pack(side='left', padx=(0, 20))
        
        ttk.Label(length_frame, text="Test Length:").pack(side='left')
        self.test_length_var = tk.StringVar(value="20")
        length_combo = ttk.Combobox(length_frame, textvariable=self.test_length_var, 
                                   values=["5", "10", "20"], state="readonly", width=5)
        length_combo.pack(side='left', padx=(5, 0))
        
        ttk.Button(control_frame, text="Start New Exam", command=self.start_new_exam).pack(side='left', padx=5)
        ttk.Button(control_frame, text="Submit Exam", command=self.submit_exam).pack(side='left', padx=5)
        
        # Timer
        self.timer_label = ttk.Label(control_frame, text="Time: 00:00", font=('Arial', 12, 'bold'))
        self.timer_label.pack(side='right', padx=20)
        
        # Question display
        question_frame = ttk.LabelFrame(exam_frame, text="Question", padding=20)
        question_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        self.exam_question = tk.Text(question_frame, wrap='word', height=6, font=('Arial', 12))
        self.exam_question.pack(fill='both', expand=True, pady=(0, 20))
        
        # Answer options
        self.answer_var = tk.StringVar()
        self.answer_buttons = []
        
        for i in range(4):
            btn = ttk.Radiobutton(question_frame, text="", variable=self.answer_var, value=str(i))
            btn.pack(anchor='w', pady=5)
            self.answer_buttons.append(btn)
        
        # Navigation
        nav_frame = ttk.Frame(exam_frame)
        nav_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Button(nav_frame, text="Previous", command=self.previous_question).pack(side='left', padx=5)
        ttk.Button(nav_frame, text="Next", command=self.next_question).pack(side='left', padx=5)
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(exam_frame, mode='determinate')
        self.progress_bar.pack(fill='x', padx=20, pady=5)
        
        # Initialize exam variables
        self.exam_questions = []
        self.current_question_index = 0
        self.exam_answers = {}
        self.exam_start_time = None
        self.timer_running = False
    
    def create_exam_review_tab(self):
        """Create the exam review tab"""
        review_frame = ttk.Frame(self.notebook)
        self.notebook.add(review_frame, text="📝 Exam Review")

        # Control panel
        control_frame = ttk.Frame(review_frame)
        control_frame.pack(fill='x', padx=20, pady=10)

        ttk.Button(control_frame, text="Review All Exams", command=self.review_all_exams).pack(side='left', padx=5)
        ttk.Button(control_frame, text="Review Recent Exams", command=self.review_recent_exams).pack(side='left', padx=5)

        # Review display
        self.review_text = tk.Text(review_frame, wrap='word', height=20, font=('Arial', 11))
        self.review_text.pack(fill='both', expand=True, padx=20, pady=10)

        # Initialize with no data
        self.review_text.insert(1.0, "No exam history to review.")

    def create_performance_tab(self):
        """Create the performance analytics tab"""
        performance_frame = ttk.Frame(self.notebook)
        self.notebook.add(performance_frame, text="📊 Performance Analytics")

        # Control panel
        control_frame = ttk.Frame(performance_frame)
        control_frame.pack(fill='x', padx=20, pady=10)
        
        ttk.Button(control_frame, text="Overall Performance", command=self.show_overall_performance).pack(side='left', padx=5)
        ttk.Button(control_frame, text="Category Performance", command=self.show_category_performance).pack(side='left', padx=5)
        ttk.Button(control_frame, text="Style Performance", command=self.show_style_performance).pack(side='left', padx=5)
        
        # Performance display
        self.performance_text = tk.Text(performance_frame, wrap='word', height=15, font=('Arial', 11))
        self.performance_text.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Initialize with overall performance
        self.show_overall_performance()
    
    def create_progress_tab(self):
        """Create the progress tracking tab"""
        progress_frame = ttk.Frame(self.notebook)
        self.notebook.add(progress_frame, text="📊 Progress")
        
        # Statistics
        stats_frame = ttk.LabelFrame(progress_frame, text="Statistics", padding=20)
        stats_frame.pack(fill='x', padx=20, pady=10)
        
        self.stats_text = tk.Text(stats_frame, wrap='word', height=8, font=('Arial', 11))
        self.stats_text.pack(fill='both', expand=True)
        
        # Exam history
        history_frame = ttk.LabelFrame(progress_frame, text="Exam History", padding=20)
        history_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Create treeview for exam results
        columns = ('Date', 'Score', 'Questions', 'Time', 'Percentage')
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=120)
        
        self.history_tree.pack(fill='both', expand=True)
        
        # Refresh button
        ttk.Button(progress_frame, text="Refresh Data", command=self.refresh_progress).pack(pady=10)
        
        # Load initial data
        self.refresh_progress()
    
    def on_search_change(self, *args):
        """Handle search input changes"""
        search_term = self.search_var.get().lower()
        self.update_search_results(search_term)
    
    def update_search_results(self, search_term):
        """Update search results based on search term"""
        self.results_listbox.delete(0, tk.END)
        
        for style in self.styles_data:
            if (search_term in style['name'].lower() or 
                search_term in style['category'].lower() or
                search_term in style['overallimpression'].lower()):
                self.results_listbox.insert(tk.END, style['name'])
    
    def on_style_select(self, event):
        """Handle style selection in search results"""
        selection = self.results_listbox.curselection()
        if selection:
            style_name = self.results_listbox.get(selection[0])
            self.show_style_details(style_name)
    
    def show_style_details(self, style_name):
        """Display detailed information about a selected style"""
        style = next((s for s in self.styles_data if s['name'] == style_name), None)
        if not style:
            return
        
        self.details_text.delete(1.0, tk.END)
        
        details = f"Style: {style['name']}\n"
        details += f"Category: {style['category']} ({style['number']})\n"
        details += f"Overall Impression: {style['overallimpression']}\n\n"
        
        if style.get('ibumin') and style.get('ibumax'):
            details += f"IBU Range: {style['ibumin']}-{style['ibumax']}\n"
        if style.get('abvmin') and style.get('abvmax'):
            details += f"ABV Range: {style['abvmin']}%-{style['abvmax']}%\n"
        if style.get('srmmin') and style.get('srmmax'):
            details += f"SRM Range: {style['srmmin']}-{style['srmmax']}\n"
        if style.get('ogmin') and style.get('ogmax'):
            details += f"OG Range: {style['ogmin']}-{style['ogmax']}\n"
        if style.get('fgmin') and style.get('fgmax'):
            details += f"FG Range: {style['fgmin']}-{style['fgmax']}\n"
        
        details += f"\nAroma: {style['aroma']}\n\n"
        details += f"Appearance: {style['appearance']}\n\n"
        details += f"Flavor: {style['flavor']}\n\n"
        details += f"Mouthfeel: {style['mouthfeel']}\n\n"
        
        if style.get('characteristicingredients') and style['characteristicingredients'] != '-':
            details += f"Characteristic Ingredients: {style['characteristicingredients']}\n\n"
        
        if style.get('stylecomparison') and style['stylecomparison'] != '-':
            details += f"Style Comparison: {style['stylecomparison']}\n\n"
        
        if style.get('commercialexamples') and style['commercialexamples'] != '-':
            details += f"Commercial Examples: {style['commercialexamples']}\n\n"
        
        if style.get('comments') and style['comments'] != '-':
            details += f"Comments: {style['comments']}\n\n"
        
        if style.get('history') and style['history'] != '-':
            details += f"History: {style['history']}\n\n"
        
        self.details_text.insert(1.0, details)
    
    def new_flashcard(self):
        """Generate a new flashcard"""
        # Filter questions by category if specified
        if self.category_var.get() != "All":
            available_questions = [q for q in self.questions if q['category'] == self.category_var.get()]
        else:
            available_questions = self.questions
        
        if not available_questions:
            messagebox.showinfo("No Questions", "No questions available for the selected category.")
            return
        
        self.current_flashcard = random.choice(available_questions)
        
        # Display question
        self.card_question.delete(1.0, tk.END)
        self.card_question.insert(1.0, self.current_flashcard['question'])
        
        # Clear answer
        self.card_answer.delete(1.0, tk.END)
        self.card_answer.insert(1.0, "Click 'Show Answer' to reveal the answer...")
        
        # Update progress
        self.update_flashcard_progress()
    
    def show_flashcard_answer(self):
        """Show the answer to the current flashcard"""
        if not self.current_flashcard:
            return
        
        self.card_answer.delete(1.0, tk.END)
        answer_text = f"Correct Answer: {self.current_flashcard['correct_answer']}\n\n"
        
        if 'options' in self.current_flashcard and len(self.current_flashcard['options']) > 1:
            answer_text += "Options:\n"
            for i, option in enumerate(self.current_flashcard['options']):
                marker = "✓" if option == self.current_flashcard['correct_answer'] else "✗"
                answer_text += f"{marker} {option}\n"
        
        answer_text += f"\nCategory: {self.current_flashcard['category']}"
        if 'style' in self.current_flashcard:
            answer_text += f"\nStyle: {self.current_flashcard['style']}"
        
        self.card_answer.insert(1.0, answer_text)
    
    def answer_flashcard(self, correct):
        """Record flashcard answer and update progress"""
        if not self.current_flashcard:
            return
        
        style_name = self.current_flashcard.get('style', 'Unknown')
        
        # Update database
        self.cursor.execute('''
            INSERT OR REPLACE INTO flashcard_progress 
            (style_name, correct_count, incorrect_count, last_reviewed)
            VALUES (?, 
                COALESCE((SELECT correct_count FROM flashcard_progress WHERE style_name = ?), 0) + ?,
                COALESCE((SELECT incorrect_count FROM flashcard_progress WHERE style_name = ?), 0) + ?,
                ?)
        ''', (style_name, style_name, 1 if correct else 0, 
              style_name, 0 if correct else 1, datetime.now().isoformat()))
        
        self.conn.commit()
        
        # Generate new card
        self.new_flashcard()
    
    def update_flashcard_progress(self):
        """Update flashcard progress display"""
        if self.category_var.get() != "All":
            return
        
        # Get overall progress
        self.cursor.execute('''
            SELECT SUM(correct_count), SUM(incorrect_count) 
            FROM flashcard_progress
        ''')
        result = self.cursor.fetchone()
        
        if result and result[0]:
            correct = result[0]
            incorrect = result[1] or 0
            total = correct + incorrect
            percentage = (correct / total * 100) if total > 0 else 0
            
            self.progress_label.config(text=f"Progress: {correct}/{total} correct ({percentage:.1f}%)")
    
    def on_category_change(self, event):
        """Handle category filter change"""
        self.new_flashcard()
    
    def start_new_exam(self):
        """Start a new exam with the selected number of questions"""
        # Get selected test length
        try:
            test_length = int(self.test_length_var.get())
        except ValueError:
            test_length = 20  # Default fallback
        
        # Select random questions based on test length
        self.exam_questions = random.sample(self.questions, min(test_length, len(self.questions)))
        self.current_question_index = 0
        self.exam_answers = {}
        self.exam_start_time = datetime.now()
        self.timer_running = True
        
        # Start timer
        self.update_timer()
        
        # Display first question
        self.display_exam_question()
        
        # Update progress bar
        self.progress_bar['maximum'] = len(self.exam_questions)
        self.progress_bar['value'] = 0
        
        # Update window title to show test length
        self.root.title(f"BJCP Study Guide - {test_length} Question Exam")
    
    def display_exam_question(self):
        """Display the current exam question"""
        if not self.exam_questions or self.current_question_index >= len(self.exam_questions):
            return
        
        question = self.exam_questions[self.current_question_index]
        
        # Display question
        self.exam_question.delete(1.0, tk.END)
        self.exam_question.insert(1.0, question['question'])
        
        # Display answer options
        for i, option in enumerate(question['options']):
            self.answer_buttons[i].config(text=option)
            self.answer_buttons[i].pack(anchor='w', pady=5)
        
        # Hide unused buttons
        for i in range(len(question['options']), 4):
            self.answer_buttons[i].pack_forget()
        
        # Set current answer if already answered
        if str(self.current_question_index) in self.exam_answers:
            self.answer_var.set(str(self.exam_answers[str(self.current_question_index)]))
        else:
            self.answer_var.set('')
        
        # Update progress bar
        self.progress_bar['value'] = self.current_question_index + 1
        
        # Show question type indicator
        question_type = question.get('category', 'Unknown')
        self.root.title(f"BJCP Study Guide - {question_type} Question {self.current_question_index + 1}/{len(self.exam_questions)}")
    
    def next_question(self):
        """Move to next question"""
        # Save current answer
        if self.answer_var.get():
            self.exam_answers[str(self.current_question_index)] = int(self.answer_var.get())
        
        if self.current_question_index < len(self.exam_questions) - 1:
            self.current_question_index += 1
            self.display_exam_question()
    
    def previous_question(self):
        """Move to previous question"""
        # Save current answer
        if self.answer_var.get():
            self.exam_answers[str(self.current_question_index)] = int(self.answer_var.get())
        
        if self.current_question_index > 0:
            self.current_question_index -= 1
            self.display_exam_question()
    
    def submit_exam(self):
        """Submit the exam and calculate results"""
        # Save last answer
        if self.answer_var.get():
            self.exam_answers[str(self.current_question_index)] = int(self.answer_var.get())
        
        # Calculate score and track individual question performance
        correct = 0
        total = len(self.exam_questions)
        
        for i in range(total):
            if str(i) in self.exam_answers:
                user_answer = self.exam_questions[i]['options'][self.exam_answers[str(i)]]
                is_correct = user_answer == self.exam_questions[i]['correct_answer']
                
                if is_correct:
                    correct += 1
                
                # Track individual question performance
                self.update_question_performance(self.exam_questions[i], is_correct)
        
        score = int((correct / total) * 100)
        
        # Calculate time taken
        time_taken = int((datetime.now() - self.exam_start_time).total_seconds())
        self.timer_running = False
        
        # Save results to database
        questions_json = json.dumps([q['question'] for q in self.exam_questions])
        self.cursor.execute('''
            INSERT INTO exam_results (date, score, total_questions, time_taken, questions)
            VALUES (?, ?, ?, ?, ?)
        ''', (datetime.now().isoformat(), score, total, time_taken, questions_json))
        self.conn.commit()
        
        # Show results
        result_message = f"Exam completed!\n\nScore: {correct}/{total} ({score}%)\nTime taken: {time_taken//60}:{time_taken%60:02d}\n\nResults have been saved to your progress.\n\nClick 'OK' to review the exam questions and answers."
        
        if messagebox.askokcancel("Exam Results", result_message):
            # Switch to exam review tab and show the completed exam
            self.notebook.select(3)  # Index 3 is the exam review tab
            self.review_completed_exam(score, total, time_taken, self.exam_questions)
        
        # Reset exam
        self.exam_questions = []
        self.current_question_index = 0
        self.exam_answers = {}
        self.progress_bar['value'] = 0
        
        # Reset window title
        self.root.title("BJCP Study Guide")
    
    def update_timer(self):
        """Update the exam timer"""
        if not self.timer_running:
            return
        
        if self.exam_start_time:
            elapsed = datetime.now() - self.exam_start_time
            minutes = int(elapsed.total_seconds() // 60)
            seconds = int(elapsed.total_seconds() % 60)
            self.timer_label.config(text=f"Time: {minutes:02d}:{seconds:02d}")
        
        self.root.after(1000, self.update_timer)
    
    def refresh_progress(self):
        """Refresh progress data display"""
        # Update statistics
        self.cursor.execute('''
            SELECT COUNT(*), AVG(score), MIN(score), MAX(score)
            FROM exam_results
        ''')
        result = self.cursor.fetchone()
        
        if result and result[0]:
            total_exams = result[0]
            avg_score = result[1] or 0
            min_score = result[2] or 0
            max_score = result[3] or 0
            
            stats_text = f"Total Exams Taken: {total_exams}\n"
            stats_text += f"Average Score: {avg_score:.1f}%\n"
            stats_text += f"Best Score: {max_score}%\n"
            stats_text += f"Lowest Score: {min_score}%\n\n"
            
            # Recent performance
            self.cursor.execute('''
                SELECT score FROM exam_results 
                ORDER BY date DESC LIMIT 5
            ''')
            recent_scores = [row[0] for row in self.cursor.fetchall()]
            
            if recent_scores:
                recent_avg = sum(recent_scores) / len(recent_scores)
                stats_text += f"Recent 5 Exams Average: {recent_avg:.1f}%"
            
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(1.0, stats_text)
        
        # Update exam history
        self.history_tree.delete(*self.history_tree.get_children())
        
        self.cursor.execute('''
            SELECT date, score, total_questions, time_taken
            FROM exam_results
            ORDER BY date DESC
        ''')
        
        for row in self.cursor.fetchall():
            date = datetime.fromisoformat(row[0]).strftime('%Y-%m-%d %H:%M')
            score = row[1]
            questions = row[2]
            time_taken = row[3]
            percentage = f"{score}%"
            
            self.history_tree.insert('', 'end', values=(date, score, questions, 
                                                       f"{time_taken//60}:{time_taken%60:02d}", percentage))
    
    def review_all_exams(self):
        """Review all saved exam results"""
        self.review_text.delete(1.0, tk.END)
        self.review_text.insert(1.0, "Reviewing all exam results...\n\n")

        self.cursor.execute('''
            SELECT date, score, total_questions, time_taken, questions
            FROM exam_results
            ORDER BY date DESC
        ''')
        results = self.cursor.fetchall()

        if not results:
            self.review_text.insert(tk.END, "No exam history found.\n")
            return

        for row in results:
            date = datetime.fromisoformat(row[0]).strftime('%Y-%m-%d %H:%M')
            score = row[1]
            total_questions = row[2]
            time_taken = row[3]
            questions_json = json.loads(row[4])

            self.review_text.insert(tk.END, f"Exam on {date}\n")
            self.review_text.insert(tk.END, f"Score: {score}% ({total_questions} questions)\n")
            self.review_text.insert(tk.END, f"Time taken: {time_taken//60}:{time_taken%60:02d}\n")
            self.review_text.insert(tk.END, "Questions:\n")
            for q_text in questions_json:
                self.review_text.insert(tk.END, f"- {q_text}\n")
            self.review_text.insert(tk.END, "----------------------------------------\n")

    def review_recent_exams(self):
        """Review the 5 most recent exam results"""
        self.review_text.delete(1.0, tk.END)
        self.review_text.insert(1.0, "Reviewing recent exam results...\n\n")

        self.cursor.execute('''
            SELECT date, score, total_questions, time_taken, questions
            FROM exam_results
            ORDER BY date DESC LIMIT 5
        ''')
        results = self.cursor.fetchall()

        if not results:
            self.review_text.insert(tk.END, "No recent exam history found.\n")
            return

        for row in results:
            date = datetime.fromisoformat(row[0]).strftime('%Y-%m-%d %H:%M')
            score = row[1]
            total_questions = row[2]
            time_taken = row[3]
            questions_json = json.loads(row[4])

            self.review_text.insert(tk.END, f"Exam on {date}\n")
            self.review_text.insert(tk.END, f"Score: {score}% ({total_questions} questions)\n")
            self.review_text.insert(tk.END, f"Time taken: {time_taken//60}:{time_taken%60:02d}\n")
            self.review_text.insert(tk.END, "Questions:\n")
            for q_text in questions_json:
                self.review_text.insert(tk.END, f"- {q_text}\n")
            self.review_text.insert(tk.END, "----------------------------------------\n")

    def review_completed_exam(self, score, total, time_taken, questions):
        """Display the completed exam in the review tab"""
        self.review_text.delete(1.0, tk.END)
        self.review_text.insert(1.0, f"Exam Completed!\n\nScore: {score}/{total} ({score}%)\nTime taken: {time_taken//60}:{time_taken%60:02d}\n\nQuestions:\n")
        
        for i, q in enumerate(questions):
            self.review_text.insert(tk.END, f"{i+1}. {q['question']}\n")
            self.review_text.insert(tk.END, f"  Correct Answer: {q['correct_answer']}\n")
            
            # Get user's answer if they answered this question
            if str(i) in self.exam_answers:
                user_answer_index = self.exam_answers[str(i)]
                user_answer = q['options'][user_answer_index]
                self.review_text.insert(tk.END, f"  Your Answer: {user_answer}\n")
                
                # Show if correct or incorrect
                if user_answer == q['correct_answer']:
                    self.review_text.insert(tk.END, "  Result: ✓ Correct\n")
                else:
                    self.review_text.insert(tk.END, "  Result: ✗ Incorrect\n")
            else:
                self.review_text.insert(tk.END, "  Your Answer: Not answered\n")
                self.review_text.insert(tk.END, "  Result: - Skipped\n")
            
            self.review_text.insert(tk.END, f"  Category: {q['category']}\n")
            if 'style' in q:
                self.review_text.insert(tk.END, f"  Style: {q['style']}\n")
            self.review_text.insert(tk.END, "  ----------------------------------------\n")

    def show_category_performance(self):
        """Display performance statistics grouped by category"""
        self.performance_text.delete(1.0, tk.END)
        self.performance_text.insert(1.0, "Category Performance Analysis:\n\n")
        
        # Get performance data by category
        self.cursor.execute('''
            SELECT category, 
                   SUM(correct_count) as total_correct,
                   SUM(incorrect_count) as total_incorrect,
                   COUNT(*) as question_count
            FROM question_performance 
            GROUP BY category
            ORDER BY (total_incorrect * 1.0 / (total_correct + total_incorrect)) DESC
        ''')
        
        results = self.cursor.fetchall()
        
        if not results:
            self.performance_text.insert(tk.END, "No performance data available yet.\nTake some exams to see your performance analytics!")
            return
        
        # Show top 5 worst performing categories
        self.performance_text.insert(tk.END, "Top 5 Categories You're Struggling With:\n")
        self.performance_text.insert(tk.END, "=" * 50 + "\n")
        
        for i, (category, correct, incorrect, count) in enumerate(results[:5], 1):
            total = correct + incorrect
            if total > 0:
                success_rate = (correct / total) * 100
                self.performance_text.insert(tk.END, f"{i}. {category}\n")
                self.performance_text.insert(tk.END, f"   Success Rate: {success_rate:.1f}%\n")
                self.performance_text.insert(tk.END, f"   Questions: {count}\n")
                self.performance_text.insert(tk.END, f"   Correct: {correct}, Incorrect: {incorrect}\n\n")
        
        # Show overall category performance
        self.performance_text.insert(tk.END, "\nAll Categories Performance:\n")
        self.performance_text.insert(tk.END, "=" * 50 + "\n")
        
        for category, correct, incorrect, count in results:
            total = correct + incorrect
            if total > 0:
                success_rate = (correct / total) * 100
                self.performance_text.insert(tk.END, f"{category}: {success_rate:.1f}% ({correct}/{total})\n")
    
    def show_style_performance(self):
        """Display performance statistics grouped by style"""
        self.performance_text.delete(1.0, tk.END)
        self.performance_text.insert(1.0, "Style Performance Analysis:\n\n")
        
        # Get performance data by style
        self.cursor.execute('''
            SELECT style, 
                   SUM(correct_count) as total_correct,
                   SUM(incorrect_count) as total_incorrect,
                   COUNT(*) as question_count
            FROM question_performance 
            WHERE style != '' AND style IS NOT NULL
            GROUP BY style
            ORDER BY (total_incorrect * 1.0 / (total_correct + total_incorrect)) DESC
        ''')
        
        results = self.cursor.fetchall()
        
        if not results:
            self.performance_text.insert(tk.END, "No style performance data available yet.\nTake some exams to see your performance analytics!")
            return
        
        # Show top 5 worst performing styles
        self.performance_text.insert(tk.END, "Top 5 Styles You're Struggling With:\n")
        self.performance_text.insert(tk.END, "=" * 50 + "\n")
        
        for i, (style, correct, incorrect, count) in enumerate(results[:5], 1):
            total = correct + incorrect
            if total > 0:
                success_rate = (correct / total) * 100
                self.performance_text.insert(tk.END, f"{i}. {style}\n")
                self.performance_text.insert(tk.END, f"   Success Rate: {success_rate:.1f}%\n")
                self.performance_text.insert(tk.END, f"   Questions: {count}\n")
                self.performance_text.insert(tk.END, f"   Correct: {correct}, Incorrect: {incorrect}\n\n")
        
        # Show overall style performance
        self.performance_text.insert(tk.END, "\nAll Styles Performance:\n")
        self.performance_text.insert(tk.END, "=" * 50 + "\n")
        
        for style, correct, incorrect, count in results:
            total = correct + incorrect
            if total > 0:
                success_rate = (correct / total) * 100
                self.performance_text.insert(tk.END, f"{style}: {success_rate:.1f}% ({correct}/{total})\n")

    def show_overall_performance(self):
        """Display overall performance statistics"""
        self.performance_text.delete(1.0, tk.END)
        self.performance_text.insert(1.0, "Overall Performance Summary:\n\n")
        
        # Get overall statistics
        self.cursor.execute('''
            SELECT 
                SUM(correct_count) as total_correct,
                SUM(incorrect_count) as total_incorrect,
                COUNT(DISTINCT category) as categories_attempted,
                COUNT(DISTINCT style) as styles_attempted
            FROM question_performance
        ''')
        
        result = self.cursor.fetchone()
        
        if result and result[0]:
            total_correct, total_incorrect, categories, styles = result
            total_questions = total_correct + total_incorrect
            
            if total_questions > 0:
                overall_success = (total_correct / total_questions) * 100
                
                self.performance_text.insert(tk.END, f"Total Questions Answered: {total_questions}\n")
                self.performance_text.insert(tk.END, f"Overall Success Rate: {overall_success:.1f}%\n")
                self.performance_text.insert(tk.END, f"Correct Answers: {total_correct}\n")
                self.performance_text.insert(tk.END, f"Incorrect Answers: {total_incorrect}\n")
                self.performance_text.insert(tk.END, f"Categories Attempted: {categories}\n")
                self.performance_text.insert(tk.END, f"Styles Attempted: {styles}\n\n")
                
                # Show recent performance trend
                self.cursor.execute('''
                    SELECT date, 
                           SUM(correct_count) as daily_correct,
                           SUM(incorrect_count) as daily_incorrect
                    FROM question_performance 
                    WHERE last_answered >= date('now', '-7 days')
                    GROUP BY date
                    ORDER BY date DESC
                ''')
                
                recent_results = self.cursor.fetchall()
                
                if recent_results:
                    self.performance_text.insert(tk.END, "Recent 7 Days Performance:\n")
                    self.performance_text.insert(tk.END, "=" * 40 + "\n")
                    
                    for date, correct, incorrect in recent_results:
                        daily_total = correct + incorrect
                        if daily_total > 0:
                            daily_success = (correct / daily_total) * 100
                            self.performance_text.insert(tk.END, f"{date}: {daily_success:.1f}% ({correct}/{daily_total})\n")
            else:
                self.performance_text.insert(tk.END, "No performance data available yet.\nTake some exams to see your performance analytics!")
        else:
            self.performance_text.insert(tk.END, "No performance data available yet.\nTake some exams to see your performance analytics!")

    def generate_question_hash(self, question):
        """Generate a unique hash for a question"""
        import hashlib
        question_text = f"{question['question']}_{question['category']}_{question.get('style', '')}"
        return hashlib.md5(question_text.encode()).hexdigest()
    
    def update_question_performance(self, question, is_correct):
        """Update performance statistics for a specific question"""
        question_hash = self.generate_question_hash(question)
        
        # Check if question exists in performance table
        self.cursor.execute('''
            SELECT id, correct_count, incorrect_count FROM question_performance 
            WHERE question_hash = ?
        ''', (question_hash,))
        
        result = self.cursor.fetchone()
        
        if result:
            # Update existing record
            question_id, correct_count, incorrect_count = result
            if is_correct:
                correct_count += 1
            else:
                incorrect_count += 1
            
            self.cursor.execute('''
                UPDATE question_performance 
                SET correct_count = ?, incorrect_count = ?, last_answered = ?
                WHERE id = ?
            ''', (correct_count, incorrect_count, datetime.now().isoformat(), question_id))
        else:
            # Create new record
            self.cursor.execute('''
                INSERT INTO question_performance 
                (question_hash, category, style, correct_count, incorrect_count, last_answered)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (question_hash, question['category'], question.get('style', ''), 
                  1 if is_correct else 0, 0 if is_correct else 1, datetime.now().isoformat()))
        
        self.conn.commit()
    
    def get_question_difficulty(self, question):
        """Calculate difficulty score for a question based on performance"""
        question_hash = self.generate_question_hash(question)
        
        self.cursor.execute('''
            SELECT correct_count, incorrect_count FROM question_performance 
            WHERE question_hash = ?
        ''', (question_hash,))
        
        result = self.cursor.fetchone()
        
        if result and (result[0] + result[1]) > 0:
            correct, incorrect = result
            total = correct + incorrect
            success_rate = correct / total
            # Lower success rate = higher difficulty
            difficulty = 1.0 - success_rate
            return max(0.1, min(2.0, difficulty))  # Clamp between 0.1 and 2.0
        
        return 1.0  # Default difficulty

    def __del__(self):
        """Cleanup when app is closed"""
        if hasattr(self, 'conn'):
            self.conn.close()

def main():
    root = tk.Tk()
    app = BJCPStudyApp(root)
    root.mainloop()

if __name__ == "__main__":
    main() 