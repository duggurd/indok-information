import requests
import json
import csv
import time

def fetch_course_data(course_code):
    """Fetch course data from NMBU API"""
    base_url = "https://www.nmbu.no/api/search/study-subjects"
    url = f"{base_url}?code={course_code}"
    
    print(f"Fetching: {course_code}")
    
    try:
        response = requests.get(url, timeout=10)
        
        if response.ok and response.json().get("data") and len(response.json().get("data", [])) > 0:
            data = response.json().get("data", {})[0]
            attributes = data.get("attributes", {})
            
            # Extract information
            title = attributes.get("title", "")
            credits = attributes.get("field_credits", "")
            language = attributes.get("field_subject_language", "")
            
            # Construct proper URL from path
            path_info = attributes.get("path", {})
            alias = path_info.get("alias", "")
            course_url = f"https://www.nmbu.no{alias}" if alias else ""
            
            # Extract other interesting information
            additional_info = {
                "drupal_id": attributes.get("drupal_internal__nid", ""),
                "langcode": attributes.get("langcode", "")
            }
            
            return {
                "title": title,
                "credits": credits,
                "language": language,
                "url": course_url,
                "status": "SUCCESS",
                "additional_info": json.dumps(additional_info)
            }
        else:
            return {
                "title": "",
                "credits": "",
                "language": "",
                "url": "",
                "status": "API_NO_DATA",
                "additional_info": f"Response: {response.status_code}"
            }
            
    except requests.exceptions.Timeout:
        return {
            "title": "",
            "credits": "",
            "language": "",
            "url": "",
            "status": "TIMEOUT",
            "additional_info": "Request timed out"
        }
    except requests.exceptions.RequestException as e:
        return {
            "title": "",
            "credits": "",
            "language": "",
            "url": "",
            "status": "ERROR",
            "additional_info": str(e)
        }

def main():
    input_file = "emner.csv"
    output_file = "emner_with_data.csv"
    
    # Read input CSV
    courses_data = []
    
    with open(input_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            courses_data.append(row)
    
    print(f"Found {len(courses_data)} courses to process")
    
    # Process each course
    results = []
    for i, course_row in enumerate(courses_data):
        course_code = course_row.get("Code", "")
        
        # Skip empty codes or special entries like "Masteroppgave"
        if not course_code or course_code == "Masteroppgave":
            course_data = {
                "title": "Masteroppgave" if course_code == "Masteroppgave" else "",
                "credits": "",
                "language": "",
                "url": "",
                "status": "SKIPPED",
                "additional_info": "Special entry or empty code"
            }
        else:
            course_data = fetch_course_data(course_code)
            # Small delay to be respectful to the API
            time.sleep(0.1)
        
        # Combine original data with fetched data
        result_row = {
            **course_row,
            "CourseName": course_data["title"],
            "FetchedCredits": course_data["credits"],
            "Language": course_data["language"],
            "CourseURL": course_data["url"],
            "FetchStatus": course_data["status"],
            "AdditionalInfo": course_data["additional_info"]
        }
        
        results.append(result_row)
        
        if i % 10 == 0:
            print(f"Processed {i + 1}/{len(courses_data)} courses")
    
    # Write output CSV
    if results:
        fieldnames = list(results[0].keys())
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)
        
        print(f"Results written to {output_file}")
        
        # Print summary
        status_counts = {}
        for result in results:
            status = result["FetchStatus"]
            status_counts[status] = status_counts.get(status, 0) + 1
        
        print("\nSummary:")
        for status, count in status_counts.items():
            print(f"  {status}: {count}")
    
    else:
        print("No results to write")

if __name__ == "__main__":
    main()
