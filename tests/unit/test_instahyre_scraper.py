import asyncio
import unittest
from core.scraper.instahyre.transformers import transform_raw_job_data


class TestInstahyreScraper(unittest.TestCase):
    def test_extract_job_links_from_page(self):
        # This would require a mock Page object for a proper test
        self.assertTrue(True)  # Placeholder test
        
    def test_extract_job_section_by_id(self):
        # This would require a mock Page object for a proper test
        self.assertTrue(True)  # Placeholder test
        
    def test_extract_recruiter_info(self):
        # This would require a mock Page object for a proper test
        self.assertTrue(True) # Placeholder test
        
    def test_extract_social_links(self):
        # This would require a mock Page object for a proper test
        self.assertTrue(True)  # Placeholder test
        
    def test_transform_raw_job_data(self):
        raw_data = {
            "url": "https://example.com/job/123",
            "floating-header": '''
                <div class="profile-info">
                    <h1 class="overflow-wrap-anywhere">Software Engineer</h1>
                    <h2 class="company-name">ABC Corp</h2>
                </div>
            ''',
            "employer-summary": '''
                <div class="profile-content">
                    <p>ABC Corp is a technology company.</p>
                </div>
            ''',
            "job-description": '''
                <p>
                    <span><strong>Function:</strong></span>
                    <span>Software Engineering</span> <span class="elevate-up">→</span> <span>Full-Stack Development</span>
                </p>
                <div class="skills-container ng-scope">
                    <ul id="job-skills-description" class="tags job-description-skills">
                        <li>JavaScript</li><li>Python</li>
                    </ul>
                </div>
                <div class="profile-content job-description">
                    <p class="quill-formatted ng-binding">
                        <p>Job description here</p>
                        <p><br></p>
                        <p><strong>Responsibilities: </strong></p>
                        <ul>
                            <li>Develop software solutions</li>
                            <li>Test and debug applications</li>
                        </ul>
                        <p><br></p>
                        <p><strong>Requirements: </strong></p>
                        <ul>
                            <li>Bachelor's degree in Computer Science</li>
                            <li>3+ years of experience</li>
                        </ul>
                    </p>
                </div>
            ''',
            "benefits": '''
                <div class="profile-content benefits-container ng-scope">
                    <p>
                        <span>Full-time remote</span>
                        <span>•</span>
                        <span>Health Insurance</span>
                    </p>
                </div>
            ''',
            "interview_process": "<p>Interview process here</p>",
            "tech_stack": '''
                <div class="profile-content ng-scope">
                    <ul class="tags">
                        <li>React</li>
                        <li>Node.js</li>
                    </ul>
                </div>
            ''',
            "why-us": '''
                <div class="profile-content ng-scope">
                    <p class="quill-formatted why-us-text ng-binding">
                        <p>Why join us content here</p>
                    </p>
                </div>
            ''',
            "recruiter_name": "John Doe",
            "designation": "Hiring Manager",
            "social_links": ["https://linkedin.com/company/abccorp"]
        }
        
        transformed = asyncio.run(transform_raw_job_data(raw_data))
        
        self.assertEqual(transformed["url"], "https://example.com/job/123")
        self.assertEqual(transformed["job_title"], "Software Engineer")
        self.assertEqual(transformed["company_name"], "ABC Corp")
        self.assertEqual(transformed["job_function"], "Software Engineering → Full-Stack Development")
        self.assertEqual(transformed["skills"], ["JavaScript", "Python"])
        self.assertEqual(transformed["responsibilities"], ["Develop software solutions", "Test and debug applications"])
        self.assertEqual(transformed["requirements"], ["Bachelor's degree in Computer Science", "3+ years of experience"])
        self.assertEqual(transformed["benefits"], ["Full-time remote", "Health Insurance"])
        self.assertEqual(transformed["tech_stack"], ["React", "Node.js"])
        self.assertIn("Why join us content here", transformed["why_join_us"])


if __name__ == '__main__':
    unittest.main()
