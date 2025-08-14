import csv
import os
from collections import defaultdict

def safe_filename(name):
    """Convert direction name to safe filename"""
    return name.lower().replace(' ', '_').replace('ø', 'o').replace('å', 'a').replace('æ', 'ae')

def create_index_html(directions):
    """Create the main index.html file"""
    html = """<!DOCTYPE html>
<html lang="no">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NMBU Studieretninger</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <div class="container">
        <header>
            <h1>NMBU Studieretninger</h1>
            <p>Velg en studieretning for å se emner og detaljer</p>
        </header>
        
        <main>
            <div class="directions-grid">
"""
    
    for direction in sorted(directions.keys()):
        course_count = len(directions[direction])
        filename = safe_filename(direction)
        html += f"""                <div class="direction-card">
                    <h2><a href="{filename}.html">{direction}</a></h2>
                    <p>{course_count} emner</p>
                </div>
"""
    
    html += """            </div>
        </main>
        
        <footer>
            <p>Generert fra NMBU API data</p>
        </footer>
    </div>
</body>
</html>"""
    
    return html

def create_direction_html(direction_name, courses):
    """Create HTML page for a specific direction"""
    # Group courses by category
    categories = defaultdict(list)
    for course in courses:
        categories[course['Category']].append(course)
    
    html = f"""<!DOCTYPE html>
<html lang="no">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{direction_name} - NMBU</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <div class="container">
        <header>
            <nav>
                <a href="index.html" class="back-link">← Tilbake til oversikt</a>
            </nav>
            <h1>{direction_name}</h1>
        </header>
        
        <main>
"""
    
    for category in sorted(categories.keys()):
        category_courses = categories[category]
        html += f"""            <section class="category-section">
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
            code = course['Code']
            name = course['CourseName'] or 'Ikke tilgjengelig'
            points = course['StudyPoints']
            fetched_points = course['FetchedCredits']
            language = course['Language'] or '-'
            status = course['FetchStatus']
            url = course['CourseURL']
            
            # Show study points comparison if different
            points_display = points
            if fetched_points and fetched_points != points:
                points_display = f"{points} ({fetched_points})"
            
            # Status styling
            status_class = {
                'SUCCESS': 'status-success',
                'API_NO_DATA': 'status-warning',
                'SKIPPED': 'status-info',
                'ERROR': 'status-error'
            }.get(status, 'status-unknown')
            
            link_cell = f'<a href="{url}" target="_blank">🔗</a>' if url else '-'
            
            html += f"""                            <tr>
                                <td class="course-code">{code}</td>
                                <td class="course-name">{name}</td>
                                <td class="course-points">{points_display}</td>
                                <td class="course-language">{language}</td>
                                <td class="course-link">{link_cell}</td>
                            </tr>
"""
        
        html += """                        </tbody>
                    </table>
                </div>
            </section>
"""
    
    html += """        </main>
        
        <footer>
            <p><a href="index.html">Tilbake til oversikt</a></p>
        </footer>
    </div>
</body>
</html>"""
    
    return html

def create_css():
    """Create CSS stylesheet"""
    css = """/* Reset and base styles */
* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    line-height: 1.6;
    color: #333;
    background-color: #f5f5f5;
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
    background-color: white;
    min-height: 100vh;
    box-shadow: 0 0 10px rgba(0,0,0,0.1);
}

/* Header styles */
header {
    text-align: center;
    margin-bottom: 2rem;
    padding-bottom: 1rem;
    border-bottom: 2px solid #eee;
}

header h1 {
    color: #2c5530;
    margin-bottom: 0.5rem;
    font-size: 2.5rem;
}

nav {
    margin-bottom: 1rem;
}

.back-link {
    color: #2c5530;
    text-decoration: none;
    font-weight: 500;
    padding: 0.5rem 1rem;
    border: 1px solid #2c5530;
    border-radius: 4px;
    transition: all 0.3s ease;
}

.back-link:hover {
    background-color: #2c5530;
    color: white;
}

/* Direction grid */
.directions-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 2rem;
    margin-top: 2rem;
}

.direction-card {
    background: linear-gradient(135deg, #2c5530, #4a7c59);
    color: white;
    padding: 2rem;
    border-radius: 8px;
    text-align: center;
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.direction-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 10px 25px rgba(0,0,0,0.15);
}

.direction-card h2 {
    margin-bottom: 1rem;
}

.direction-card a {
    color: white;
    text-decoration: none;
    font-size: 1.5rem;
    font-weight: bold;
}

.direction-card p {
    opacity: 0.9;
    font-size: 1.1rem;
}

/* Course sections */
.category-section {
    margin-bottom: 3rem;
}

.category-section h2 {
    color: #2c5530;
    margin-bottom: 1rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid #eee;
}

/* Table styles */
.courses-table {
    overflow-x: auto;
}

table {
    width: 100%;
    border-collapse: collapse;
    margin-bottom: 2rem;
    background: white;
    border-radius: 8px;
    overflow: hidden;
    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
}

th {
    background-color: #2c5530;
    color: white;
    padding: 1rem 0.75rem;
    text-align: left;
    font-weight: 600;
}

td {
    padding: 0.75rem;
    border-bottom: 1px solid #eee;
}

tr:hover {
    background-color: #f8f9fa;
}

.course-code {
    font-family: 'Courier New', monospace;
    font-weight: bold;
    color: #2c5530;
}

.course-name {
    max-width: 300px;
}

.course-points {
    text-align: center;
    font-weight: 600;
}

.course-language {
    font-size: 0.9rem;
}

.course-link {
    text-align: center;
}

.course-link a {
    text-decoration: none;
    font-size: 1.2rem;
}

/* Status indicators */
.status-success {
    color: #28a745;
    font-weight: 600;
}

.status-warning {
    color: #ffc107;
    font-weight: 600;
}

.status-info {
    color: #17a2b8;
    font-weight: 600;
}

.status-error {
    color: #dc3545;
    font-weight: 600;
}

/* Footer */
footer {
    text-align: center;
    margin-top: 3rem;
    padding-top: 2rem;
    border-top: 1px solid #eee;
    color: #666;
}

footer a {
    color: #2c5530;
    text-decoration: none;
}

/* Responsive design */
@media (max-width: 768px) {
    .container {
        padding: 1rem;
    }
    
    header h1 {
        font-size: 2rem;
    }
    
    .directions-grid {
        grid-template-columns: 1fr;
        gap: 1rem;
    }
    
    table {
        font-size: 0.9rem;
    }
    
    th, td {
        padding: 0.5rem 0.25rem;
    }
    
    .course-name {
        max-width: 200px;
    }
}
"""
    return css

def main():
    # Create output directory
    output_dir = "website"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    # Read the CSV data
    data = []
    with open('emner_with_data.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(row)
    
    # Group by direction
    directions = defaultdict(list)
    for row in data:
        directions[row['Direction']].append(row)
    
    print(f"Creating website with {len(directions)} directions...")
    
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
    
    print(f"\nWebsite generated successfully in '{output_dir}' directory!")
    print(f"Open '{output_dir}/index.html' in your browser to view the website.")

if __name__ == "__main__":
    main()
