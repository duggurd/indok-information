import json
import os
from collections import defaultdict
import html

def safe_filename(name):
    """Convert direction name to safe filename"""
    return name.lower().replace(' ', '_').replace('ø', 'o').replace('å', 'a').replace('æ', 'ae')

def clean_html_text(text):
    """Clean HTML text content"""
    if not text or text == "None":
        return ""
    # Remove HTML tags and decode entities
    import re
    text = re.sub(r'<[^>]+>', '', str(text))
    text = html.unescape(text)
    return text.strip()

def create_index_html(directions):
    """Create the main index.html file"""
    html_content = """<!DOCTYPE html>
<html lang="no">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>INDØK studieretninger | NMBU</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>INDØK studieretninger</h1>
            <p>Studieretninger innen <a href="https://www.nmbu.no/studier/master-5-aar/industriell-okonomi" target="_blank">Industriell Økonomi</a> masterprogrammet ved NMBU</p>
            <div class="program-description">
                <p>Sivilingeniørutdanningen i Industriell økonomi ved NMBU kombinerer teknologisk kompetanse med økonomisk og administrativ innsikt. Programmet gir studentene en solid forståelse av både teknologiske og økonomiske aspekter, noe som forbereder dem for lederroller i et bredt spekter av industrier. Gjennom en tverrfaglig tilnærming utvikler studentene evnen til å løse komplekse problemer og ta strategiske beslutninger i teknologidrevne organisasjoner.</p>
            </div>
        </header>
        
        <main>
            <div class="directions-grid">
"""
    
    for direction in sorted(directions.keys()):
        course_count = len(directions[direction])
        filename = safe_filename(direction)
        html_content += f"""                <a href="{filename}.html" class="direction-card-link">
                    <div class="direction-card">
                        <h2>{direction}</h2>
                        <p>{course_count} emner</p>
                    </div>
                </a>
"""
    
    html_content += """            </div>
        </main>
        
        <footer>
            <p>Generert fra NMBU API data med detaljert emneinformasjon</p>
        </footer>
    </div>
</body>
</html>"""
    
    return html_content

def create_direction_html(direction_name, courses):
    """Create HTML page for a specific direction"""
    # Group courses by category
    categories = defaultdict(list)
    for course in courses:
        categories[course['category']].append(course)
    
    html_content = f"""<!DOCTYPE html>
<html lang="no">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{direction_name} | INDØK studieretninger | NMBU</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <div class="container">
        <header>
            <nav>
                <a href="index.html" class="back-link">Tilbake til oversikt</a>
            </nav>
            <h1>{direction_name}</h1>
        </header>
        
        <main>
"""
    
    for category in sorted(categories.keys()):
        category_courses = categories[category]
        html_content += f"""            <section class="category-section">
                <h2>{category}</h2>
                <div class="courses-table">
                    <table>
                        <thead>
                            <tr>
                                <th>Kode</th>
                                <th>Emnenavn</th>
                                <th>Studiepoeng</th>
                                <th>Språk</th>
                                <th>Link</th>
                            </tr>
                        </thead>
                        <tbody>
"""
        
        for course in category_courses:
            code = course['code']
            basic_data = course.get('basic_data', {})
            detailed_data = course.get('detailed_data', {})
            
            name = basic_data.get('title', 'Ikke tilgjengelig')
            points = course['study_points']
            fetched_points = basic_data.get('credits', '')
            language = basic_data.get('language', '-')
            status = basic_data.get('status', '')
            
            # Build course URL
            path = basic_data.get('path', '')
            course_url = f"https://www.nmbu.no{path}" if path else ""
            
            # Show study points comparison if different
            points_display = points
            if fetched_points and fetched_points != points:
                points_display = f"{points} ({fetched_points})"
            
            # Language styling
            language_class = 'language-norsk' if 'NORSK' in language and 'ENGELSK' not in language else \
                            'language-engelsk' if 'ENGELSK' in language and 'NORSK' not in language else \
                            'language-mixed' if language and language != '-' else ''
            
            # Link styling
            link_cell = f'<a href="{course_url}" target="_blank">🔗</a>' if course_url else '-'
            
            # Generate course detail modal content
            learning_outcomes = clean_html_text(detailed_data.get('learning_outcomes', ''))
            teaching_activities = clean_html_text(detailed_data.get('teaching_activities', ''))
            prerequisites = clean_html_text(detailed_data.get('prerequisites', ''))
            mandatory_activity = clean_html_text(detailed_data.get('mandatory_activity', ''))
            subject_level = clean_html_text(detailed_data.get('subject_level', ''))
            
            # Generate avatar-like first letter for course code
            first_letter = code[0] if code else "?"
            
            # Create expandable row with detailed information
            has_details = any([learning_outcomes, teaching_activities, prerequisites, mandatory_activity, subject_level])
            
            html_content += f"""                            <tr class="course-row {'expandable' if has_details else ''}" onclick="{'toggleDetails(this)' if has_details else ''}">
                                <td class="course-code" data-letter="{first_letter}">{code}</td>
                                <td class="course-name">{name}</td>
                                <td class="course-points">{points_display}</td>
                                <td class="course-language {language_class}">{language}</td>
                                <td class="course-link">{link_cell}</td>
                            </tr>
"""
            
            # Add detailed row if we have information
            if has_details:
                html_content += f"""                            <tr class="course-details" style="display: none;">
                                <td colspan="5">
                                    <div class="details-content">
"""
                if subject_level:
                    html_content += f"""                                        <div class="detail-item">
                                            <strong>Nivå:</strong> {subject_level}
                                        </div>
"""
                if learning_outcomes:
                    html_content += f"""                                        <div class="detail-item">
                                            <strong>Læringsutbytte:</strong> {learning_outcomes}
                                        </div>
"""
                if teaching_activities:
                    html_content += f"""                                        <div class="detail-item">
                                            <strong>Læringsaktiviteter:</strong> {teaching_activities}
                                        </div>
"""
                if mandatory_activity:
                    html_content += f"""                                        <div class="detail-item">
                                            <strong>Obligatorisk aktivitet:</strong> {mandatory_activity}
                                        </div>
"""
                if prerequisites:
                    html_content += f"""                                        <div class="detail-item">
                                            <strong>Forutsetninger:</strong> {prerequisites}
                                        </div>
"""
                
                html_content += """                                    </div>
                                </td>
                            </tr>
"""
        
        html_content += """                        </tbody>
                    </table>
                </div>
            </section>
"""
    
    html_content += """        </main>
        
        <footer>
            <p><a href="index.html">Tilbake til oversikt</a></p>
        </footer>
    </div>

    <script>
        function toggleDetails(row) {
            const detailsRow = row.nextElementSibling;
            if (detailsRow && detailsRow.classList.contains('course-details')) {
                const isVisible = detailsRow.style.display !== 'none';
                detailsRow.style.display = isVisible ? 'none' : 'table-row';
                row.classList.toggle('expanded', !isVisible);
            }
        }
    </script>
</body>
</html>"""
    
    return html_content

def create_css():
    """Create enhanced CSS stylesheet"""
    css = """/* Reset and base styles */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

:root {
    --primary-color: #0071e3;
    --primary-light: #47a9ff;
    --primary-dark: #0058b0;
    --text-primary: #1d1d1f;
    --text-secondary: #6e6e73;
    --background-light: #f5f5f7;
    --background-white: #ffffff;
    --card-shadow: 0 4px 24px rgba(0, 0, 0, 0.08);
    --transition-smooth: all 0.3s cubic-bezier(0.25, 0.1, 0.25, 1);
    --border-radius: 12px;
    --spacing-xs: 0.5rem;
    --spacing-sm: 1rem;
    --spacing-md: 1.5rem;
    --spacing-lg: 2rem;
    --spacing-xl: 3rem;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'SF Pro Icons', 'Helvetica Neue', Helvetica, Arial, sans-serif;
    line-height: 1.5;
    color: var(--text-primary);
    background-color: var(--background-light);
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: var(--spacing-lg) var(--spacing-md);
}

/* Header styles */
header {
    text-align: center;
    margin-bottom: var(--spacing-xl);
    padding-bottom: var(--spacing-md);
    position: relative;
}

header h1 {
    color: var(--text-primary);
    margin-bottom: var(--spacing-xs);
    font-size: 2.5rem;
    font-weight: 600;
    letter-spacing: -0.025em;
}

header p {
    color: var(--text-secondary);
    font-size: 1.25rem;
    max-width: 600px;
    margin: 0 auto;
}

header a {
    color: var(--primary-color);
    text-decoration: none;
    font-weight: 500;
    transition: var(--transition-smooth);
    border-bottom: 1px solid rgba(0, 113, 227, 0.3);
    padding-bottom: 2px;
}

header a:hover {
    border-bottom-color: var(--primary-color);
}

.program-description {
    margin: var(--spacing-md) auto;
    max-width: 800px;
    background-color: rgba(0, 113, 227, 0.05);
    padding: var(--spacing-md);
    border-radius: var(--border-radius);
    border-left: 4px solid var(--primary-color);
}

.program-description p {
    color: var(--text-primary);
    font-size: 1rem;
    line-height: 1.6;
    text-align: left;
}

nav {
    margin-bottom: var(--spacing-md);
    display: flex;
    justify-content: flex-start;
}

.back-link {
    display: inline-flex;
    align-items: center;
    color: var(--primary-color);
    text-decoration: none;
    font-weight: 500;
    padding: var(--spacing-xs) var(--spacing-sm);
    border-radius: var(--border-radius);
    transition: var(--transition-smooth);
    background-color: rgba(0, 113, 227, 0.1);
}

.back-link:hover {
    background-color: rgba(0, 113, 227, 0.2);
}

.back-link::before {
    content: "←";
    margin-right: 0.5rem;
    font-size: 1.1em;
}

/* Direction grid */
.directions-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: var(--spacing-lg);
    margin-top: var(--spacing-lg);
}

.direction-card-link {
    text-decoration: none;
    color: inherit;
    display: block;
    transition: var(--transition-smooth);
}

.direction-card-link:focus {
    outline: none;
    box-shadow: 0 0 0 3px rgba(0, 113, 227, 0.4);
    border-radius: var(--border-radius);
}

.direction-card {
    background: var(--background-white);
    color: var(--text-primary);
    padding: var(--spacing-lg);
    border-radius: var(--border-radius);
    text-align: center;
    transition: var(--transition-smooth);
    box-shadow: var(--card-shadow);
    position: relative;
    overflow: hidden;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    min-height: 200px;
    cursor: pointer;
}

.direction-card::after {
    content: "";
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: var(--primary-color);
    transform: scaleX(0);
    transform-origin: 0 50%;
    transition: transform 0.5s cubic-bezier(0.25, 0.1, 0.25, 1);
}

.direction-card-link:hover .direction-card {
    transform: translateY(-5px);
    box-shadow: 0 12px 30px rgba(0, 0, 0, 0.12);
}

.direction-card-link:hover .direction-card::after {
    transform: scaleX(1);
}

.direction-card h2 {
    margin-bottom: var(--spacing-sm);
    position: relative;
    z-index: 1;
    color: var(--text-primary);
    font-size: 1.5rem;
    font-weight: 600;
    letter-spacing: -0.02em;
    transition: var(--transition-smooth);
}

.direction-card-link:hover .direction-card h2 {
    color: var(--primary-color);
}

.direction-card p {
    color: var(--text-secondary);
    font-size: 1.1rem;
    position: relative;
    z-index: 1;
}

/* Course sections */
.category-section {
    margin-bottom: var(--spacing-xl);
    background-color: var(--background-white);
    border-radius: var(--border-radius);
    box-shadow: var(--card-shadow);
    padding: var(--spacing-lg);
    transition: var(--transition-smooth);
}

.category-section:hover {
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
}

.category-section h2 {
    color: var(--text-primary);
    margin-bottom: var(--spacing-md);
    padding-bottom: var(--spacing-xs);
    border-bottom: 1px solid rgba(0, 0, 0, 0.1);
    font-weight: 600;
    letter-spacing: -0.02em;
}

/* Table styles */
.courses-table {
    overflow-x: auto;
    border-radius: var(--border-radius);
    background-color: var(--background-white);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}

table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    margin-bottom: var(--spacing-md);
}

thead {
    position: sticky;
    top: 0;
    z-index: 10;
}

th {
    background-color: var(--background-white);
    color: var(--text-secondary);
    padding: var(--spacing-sm) var(--spacing-md);
    text-align: left;
    font-weight: 500;
    font-size: 0.9rem;
    border-bottom: 1px solid rgba(0, 0, 0, 0.08);
    letter-spacing: 0.02em;
    text-transform: uppercase;
}

th:first-child {
    padding-left: var(--spacing-lg);
    border-top-left-radius: var(--border-radius);
}

th:last-child {
    padding-right: var(--spacing-lg);
    border-top-right-radius: var(--border-radius);
}

td {
    padding: var(--spacing-md);
    border-bottom: 1px solid rgba(0, 0, 0, 0.04);
    transition: var(--transition-smooth);
    vertical-align: middle;
}

td:first-child {
    padding-left: var(--spacing-lg);
}

td:last-child {
    padding-right: var(--spacing-lg);
}

tr {
    transition: var(--transition-smooth);
    height: 72px;
}

tr:last-child td {
    border-bottom: none;
}

tr:last-child td:first-child {
    border-bottom-left-radius: var(--border-radius);
}

tr:last-child td:last-child {
    border-bottom-right-radius: var(--border-radius);
}

.course-row:hover {
    background-color: rgba(0, 0, 0, 0.02);
}

.course-row.expandable {
    cursor: pointer;
}

.course-row.expandable:hover {
    background-color: rgba(0, 113, 227, 0.05);
}

.course-row.expanded {
    background-color: rgba(0, 113, 227, 0.08);
}

/* Course code column with avatar styling */
.course-code {
    font-family: 'SF Mono', 'Menlo', 'Monaco', 'Courier New', monospace;
    font-weight: 600;
    color: var(--text-primary);
    letter-spacing: -0.02em;
    display: flex;
    align-items: center;
    gap: var(--spacing-sm);
}

.course-code::before {
    content: attr(data-letter);
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 40px;
    height: 40px;
    background-color: #f0f0f0;
    border-radius: 50%;
    background-size: cover;
    background-position: center;
    flex-shrink: 0;
    font-weight: 500;
    color: #666;
    font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'SF Pro Icons', 'Helvetica Neue', Helvetica, Arial, sans-serif;
}

/* Course name styling */
.course-name {
    font-weight: 500;
    color: var(--text-primary);
}

/* Course points styling */
.course-points {
    text-align: center;
    font-weight: 600;
    color: var(--text-primary);
}

/* Status pills */
.course-language {
    display: inline-flex;
    align-items: center;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.85rem;
    font-weight: 500;
    position: relative;
}

.course-language::before {
    content: "";
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    margin-right: 8px;
}

/* Language-specific styling */
.language-norsk {
    background-color: rgba(52, 199, 89, 0.1);
    color: #34c759;
}

.language-norsk::before {
    background-color: #34c759;
}

.language-engelsk {
    background-color: rgba(255, 149, 0, 0.1);
    color: #ff9500;
}

.language-engelsk::before {
    background-color: #ff9500;
}

.language-mixed {
    background-color: rgba(0, 122, 255, 0.1);
    color: #007aff;
}

.language-mixed::before {
    background-color: #007aff;
}

/* Link styling */
.course-link {
    text-align: right;
}

.course-link a {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    text-decoration: none;
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background-color: rgba(0, 0, 0, 0.03);
    color: #ccc;
    font-size: 18px;
    transition: var(--transition-smooth);
}

.course-link a:hover {
    background-color: rgba(0, 0, 0, 0.06);
    color: #999;
}

/* Course details styling */
.course-details {
    background-color: rgba(0, 113, 227, 0.02);
}

.course-details td {
    padding: 0;
    border-bottom: 1px solid rgba(0, 0, 0, 0.04);
}

.details-content {
    padding: var(--spacing-md) var(--spacing-lg);
}

.detail-item {
    margin-bottom: var(--spacing-sm);
    line-height: 1.6;
}

.detail-item strong {
    color: var(--text-primary);
    display: block;
    margin-bottom: 0.25rem;
}

.detail-item:last-child {
    margin-bottom: 0;
}

/* Footer */
footer {
    text-align: center;
    margin-top: var(--spacing-xl);
    padding-top: var(--spacing-lg);
    color: var(--text-secondary);
}

footer a {
    color: var(--primary-color);
    text-decoration: none;
    font-weight: 500;
    transition: var(--transition-smooth);
}

footer a:hover {
    text-decoration: underline;
}

/* Responsive design */
@media (max-width: 768px) {
    :root {
        --spacing-lg: 1.5rem;
        --spacing-xl: 2rem;
    }
    
    .container {
        padding: var(--spacing-sm);
    }
    
    header h1 {
        font-size: 2rem;
    }
    
    .directions-grid {
        grid-template-columns: 1fr;
        gap: var(--spacing-md);
    }
    
    .category-section {
        padding: var(--spacing-md);
    }
    
    table {
        font-size: 0.9rem;
    }
    
    th, td {
        padding: var(--spacing-xs);
    }
}"""
    return css

def main():
    # Create output directory
    output_dir = "website"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Read the JSON data
    try:
        with open('courses_data.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print("Error: courses_data.json not found. Please run enhanced_course_fetcher.py first.")
        return
    
    # Group by direction
    directions = defaultdict(list)
    for course in data:
        directions[course['direction']].append(course)
    
    print(f"Creating enhanced website with {len(directions)} directions...")
    
    # Create main index.html
    index_html = create_index_html(directions)
    with open(os.path.join(output_dir, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(index_html)
    print(f"Created index.html")
    
    # Create direction pages
    for direction_name, courses in directions.items():
        filename = safe_filename(direction_name)
        direction_html = create_direction_html(direction_name, courses)
        with open(os.path.join(output_dir, f'{filename}.html'), 'w', encoding='utf-8') as f:
            f.write(direction_html)
        print(f"Created {filename}.html ({len(courses)} courses)")
    
    # Create CSS file
    css = create_css()
    with open(os.path.join(output_dir, 'styles.css'), 'w', encoding='utf-8') as f:
        f.write(css)
    print(f"Created styles.css")
    
    print(f"\nEnhanced website generated successfully in '{output_dir}' directory!")
    print(f"Open '{output_dir}/index.html' in your browser to view the website.")
    print(f"Features: Detailed course information, expandable rows, improved styling")

if __name__ == "__main__":
    main()
