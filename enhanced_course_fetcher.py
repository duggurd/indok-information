import requests_cache
import requests
import json
import csv
import time
import os
from datetime import timedelta

# Install cache for HTTP requests
# Cache expires after 1 week
requests_cache.install_cache(
    'nmbu_course_cache',
    backend='sqlite',
    expire_after=timedelta(days=7)
)

def fetch_course_basic_data(course_code):
    """Fetch basic course data from NMBU API"""
    base_url = "https://www.nmbu.no/api/search/study-subjects"
    url = f"{base_url}?code={course_code}"
    
    print(f"Fetching basic data for: {course_code}")
    
    try:
        response = requests.get(url, timeout=10)
        
        if response.ok and response.json().get("data") and len(response.json().get("data", [])) > 0:
            data = response.json().get("data", {})[0]
            
            # Extract basic information
            attributes = data.get("attributes", {})
            
            # Get self.href for detailed data
            self_href = data.get("links", {}).get("self", {}).get("href")
            
            return {
                "code": course_code,
                "title": attributes.get("title", ""),
                "credits": attributes.get("field_credits", ""),
                "language": attributes.get("field_subject_language", ""),
                "path": attributes.get("path", {}).get("alias", ""),
                "self_href": self_href,
                "status": "SUCCESS"
            }
        else:
            return {
                "code": course_code,
                "title": "",
                "credits": "",
                "language": "",
                "path": "",
                "self_href": None,
                "status": "API_NO_DATA",
                "additional_info": f"Response: {response.status_code}"
            }
            
    except requests.exceptions.Timeout:
        return {
            "code": course_code,
            "title": "",
            "credits": "",
            "language": "",
            "path": "",
            "self_href": None,
            "status": "TIMEOUT",
            "additional_info": "Request timed out"
        }
    except requests.exceptions.RequestException as e:
        return {
            "code": course_code,
            "title": "",
            "credits": "",
            "language": "",
            "path": "",
            "self_href": None,
            "status": "ERROR",
            "additional_info": str(e)
        }

def fetch_course_detailed_data(self_href):
    """Fetch detailed course data from the self.href URL"""
    if not self_href:
        return {}
    
    print(f"Fetching detailed data from: {self_href}")
    
    try:
        response = requests.get(self_href, timeout=15)
        
        if response.ok:
            data = response.json().get("data", {})
            attributes = data.get("attributes", {})
            
            # Extract the most useful fields - handle different field structures
            detailed_data = {}
            
            # Learning outcomes
            if isinstance(attributes.get("field_learning_outcomes"), dict):
                detailed_data["learning_outcomes"] = attributes.get("field_learning_outcomes", {}).get("value", "")
            else:
                detailed_data["learning_outcomes"] = str(attributes.get("field_learning_outcomes", ""))
                
            # Intro
            if isinstance(attributes.get("field_intro"), dict):
                detailed_data["intro"] = attributes.get("field_intro", {}).get("value", "")
            else:
                detailed_data["intro"] = str(attributes.get("field_intro", ""))
                
            # Prerequisites
            if isinstance(attributes.get("field_prerequisites"), dict):
                detailed_data["prerequisites"] = attributes.get("field_prerequisites", {}).get("value", "")
            else:
                detailed_data["prerequisites"] = str(attributes.get("field_prerequisites", ""))
                
            # Other fields
            detailed_data["subject_level"] = str(attributes.get("field_subject_level_name", ""))
            
            # Teaching activities
            if isinstance(attributes.get("field_learning_actvities"), dict):
                detailed_data["teaching_activities"] = attributes.get("field_learning_actvities", {}).get("value", "")
            else:
                detailed_data["teaching_activities"] = str(attributes.get("field_learning_actvities", ""))
                
            # Mandatory activity
            if isinstance(attributes.get("field_mandatory_activity"), dict):
                detailed_data["mandatory_activity"] = attributes.get("field_mandatory_activity", {}).get("value", "")
            else:
                detailed_data["mandatory_activity"] = str(attributes.get("field_mandatory_activity", ""))
                
            # Examination details
            if isinstance(attributes.get("field_subject_examination_detail"), dict):
                detailed_data["examination_details"] = attributes.get("field_subject_examination_detail", {}).get("value", "")
            else:
                detailed_data["examination_details"] = str(attributes.get("field_subject_examination_detail", ""))
                
            # Syllabus
            if isinstance(attributes.get("field_syllabus"), dict):
                detailed_data["syllabus"] = attributes.get("field_syllabus", {}).get("value", "")
            else:
                detailed_data["syllabus"] = str(attributes.get("field_syllabus", ""))
            
            return detailed_data
        else:
            print(f"Failed to get detailed data: {response.status_code}")
            return {}
            
    except Exception as e:
        print(f"Error fetching detailed data: {str(e)}")
        return {}

def process_courses_from_csv(input_file):
    """Process courses from CSV file and return enriched data"""
    courses_data = []
    
    with open(input_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            courses_data.append(row)
    
    print(f"Found {len(courses_data)} courses to process")
    
    results = []
    for i, course_row in enumerate(courses_data):
        course_code = course_row.get("Code", "")
        
        # Skip empty codes or special entries like "Masteroppgave"
        if not course_code or course_code == "Masteroppgave":
            basic_data = {
                "code": course_code,
                "title": "Masteroppgave" if course_code == "Masteroppgave" else "",
                "credits": "",
                "language": "",
                "path": "",
                "self_href": None,
                "status": "SKIPPED",
                "additional_info": "Special entry or empty code"
            }
            detailed_data = {}
        else:
            basic_data = fetch_course_basic_data(course_code)
            
            # Add a small delay between basic and detailed requests
            time.sleep(0.1)
            
            # Only fetch detailed data if basic data was successful
            if basic_data["status"] == "SUCCESS" and basic_data["self_href"]:
                detailed_data = fetch_course_detailed_data(basic_data["self_href"])
            else:
                detailed_data = {}
        
        # Combine original CSV data with fetched data
        result = {
            "direction": course_row.get("Direction", ""),
            "category": course_row.get("Category", ""),
            "code": course_code,
            "study_points": course_row.get("StudyPoints", ""),
            "basic_data": basic_data,
            "detailed_data": detailed_data
        }
        
        results.append(result)
        
        if (i + 1) % 5 == 0 or (i + 1) == len(courses_data):
            print(f"Processed {i + 1}/{len(courses_data)} courses")
    
    return results

def main():
    input_file = "emner.csv"
    output_file = "courses_data.json"
    
    # Process courses
    results = process_courses_from_csv(input_file)
    
    # Write output JSON
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"Results written to {output_file}")
    
    # Print summary
    status_counts = {}
    for result in results:
        status = result["basic_data"]["status"]
        status_counts[status] = status_counts.get(status, 0) + 1
    
    print("\nSummary:")
    for status, count in status_counts.items():
        print(f"  {status}: {count}")

if __name__ == "__main__":
    main()
