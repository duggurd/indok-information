# INDØK Studieretninger Website

En modern, interaktiv nettside som viser studieretninger innen Industriell Økonomi (INDØK) ved NMBU med detaljert emneinformasjon og vanskelighetsgrad estimater.

## 📁 Repository Structure

```
studyplan_information/
├── README.md                              # This file
├── emner.csv                             # Input: Original course data from study plan
├── enhanced_course_fetcher.py            # Script: Fetch detailed course data from NMBU API
├── json_website_generator.py             # Script: Generate website from course data
├── courses_data_with_difficulty.json    # Data: Enhanced course data with difficulty estimates
├── nmbu_course_cache.sqlite             # Cache: HTTP request cache (auto-generated)
├── website_enhancement_suggestions.md    # Documentation: Future enhancement ideas
├── Studieplan Industriell økonomi 2025.pdf  # Reference: Original study plan PDF
└── website/                              # Output: Generated website
    ├── index.html                        # Main page with all directions
    ├── byggeteknikk.html                # Direction-specific pages
    ├── datavitenskap.html
    ├── energifysikk.html
    ├── innovasjon_og_produktutvikling.html
    ├── maskindesign_og_driftsteknologi.html
    ├── error.html                        # Error page
    └── styles.css                        # Website styling
```

## 🚀 Usage

### Step 1: Fetch Course Data
```bash
python enhanced_course_fetcher.py
```
This script will:
- Read course codes from `emner.csv`
- Fetch detailed information from NMBU API
- Calculate difficulty estimates
- Save enhanced data to `courses_data_with_difficulty.json`
- Use caching to avoid repeated API calls

### Step 2: Generate Website
```bash
python json_website_generator.py
```
This script will:
- Read the enhanced course data
- Generate all HTML pages in the `website/` directory
- Create responsive CSS styling
- Include difficulty estimates and detailed course information

### Step 3: View Website
Open `website/index.html` in your browser or serve the website directory.

## ✨ Features

### Course Information
- **Detailed course data** from NMBU API
- **Learning outcomes** and prerequisites
- **Teaching activities** and mandatory requirements
- **Examination details** and syllabus information
- **Study points** and language information

### Difficulty Estimation
- **Algorithmic assessment** based on:
  - Study points and subject level
  - Prerequisites complexity
  - Learning outcomes analysis
  - Teaching format intensity
  - Language requirements
- **Visual indicators** with color-coded badges
- **Transparent methodology** with detailed explanations
- **Clear disclaimers** about estimation limitations

### Website Design
- **Apple-inspired design** with clean typography
- **Responsive layout** for all devices
- **Interactive tables** with expandable course details
- **Direction-specific pages** with tailored descriptions
- **Modern UI elements** including cards, badges, and smooth animations

### Technical Features
- **HTTP caching** for improved performance
- **Error handling** for failed API requests
- **Data validation** and clean HTML output
- **Accessibility considerations** in design

## 📊 Data Sources

- **Input Data**: `emner.csv` (extracted from NMBU study plan)
- **API Source**: NMBU Course Search API (`https://www.nmbu.no/api/search/study-subjects`)
- **Enhanced Data**: Combines original data with fetched details and difficulty estimates

## 🎯 Difficulty Estimation Algorithm

The difficulty score (0-15 scale) considers:

1. **Study Points** (1-3 points)
2. **Subject Level** (1-4 points)
3. **Prerequisites** (0-3 points)
4. **Learning Outcomes Complexity** (1-3 points)
5. **Language Requirements** (0-1 points)
6. **Mandatory Activities** (0-1 points)
7. **Teaching Format** (0-1 points)

**Difficulty Levels:**
- 0-4: Lett (Easy)
- 5-7: Moderat (Moderate)
- 8-10: Krevende (Challenging)
- 11-13: Vanskelig (Difficult)
- 14-15: Svært vanskelig (Very Difficult)

## 🔧 Dependencies

### Python Packages
```bash
pip install requests requests-cache
```

### System Requirements
- Python 3.7+
- Internet connection for API access
- Modern web browser for viewing website

## 📈 Future Enhancements

See `website_enhancement_suggestions.md` for detailed ideas including:
- Interactive study path planner
- Course recommendation system
- Progress tracking
- Community features
- Advanced analytics

## 🏗️ Development

### Adding New Features
1. Modify `enhanced_course_fetcher.py` for data enhancements
2. Update `json_website_generator.py` for website changes
3. Test with sample data before full regeneration

### Updating Course Data
1. Replace `emner.csv` with new study plan data
2. Run `enhanced_course_fetcher.py` to refresh API data
3. Regenerate website with `json_website_generator.py`

### Cache Management
- Cache stored in `nmbu_course_cache.sqlite`
- Expires after 7 days automatically
- Delete file to force fresh API calls

## 📝 Notes

- **API Rate Limiting**: Small delays included to be respectful to NMBU servers
- **Data Accuracy**: Course information is fetched directly from NMBU's official API
- **Difficulty Estimates**: Based on objective course metadata, individual experience may vary
- **Browser Compatibility**: Optimized for modern browsers (Chrome, Firefox, Safari, Edge)

---

*Last updated: December 2024*

