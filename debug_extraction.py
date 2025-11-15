from bs4 import BeautifulSoup
import re

# Sample HTML that's causing issues based on the terminal output
why_us_html = '''
<div class="profile-content ng-scope">
    <p ng-bind-html="employer.why_us | newlines | unsafe" class="quill-formatted why-us-text ng-binding">
        <p>Our team solves real-world problems and brings to life the products and features that customers rely on in their restaurants. Our offices in Chennai and Bangalore are vibrant spaces with Toasters from all department areas such as Engineering, IT, Customer Care, and General & Administrative.</p>
        <p><br></p>
        <p>At Toast our employees are our secret ingredient. When they are powered to succeed, Toast succeeds. The restaurant industry is one of the most diverse industries. We embrace and are excited by this diversity, believing that only through authenticity, inclusivity, high standards of respect and trust, and leading with humility will we be able to achieve our goals. We strive to bake inclusive principles into our company and diversity into our design.</p>
        <p><br></p>
        <p>Check out https://careers.Toasttab.com/india to learn more.</p>
    </p>
</div>
'''

benefits_html = '''
<div class="profile-content benefits-container ng-scope">
    <p>
        <span>Sabbatical</span>
        <span>•</span>
        <span>Professional Development Reimbursement</span>
        <span>•</span>
        <span>In-office meals & Transport assistance</span>
        <span>•</span>
        <span>Medical coverage</span>
        <span>•</span>
        <span>Maternity & Paternity Leave</span>
        <span>•</span>
        <span>Wedding & Newborn gifts</span>
        <span>•</span>
        <span>ESPP</span>
        <span>•</span>
        <span>Company Volunteer Events & Donation Matching</span>
    </p>
</div>
'''

interview_process_html = '''
<div class="profile-content ng-scope">
    <p ng-bind-html="employer.interview_process | newlines | unsafe" class="quill-formatted ng-binding">
        <p><strong>What does your candidate process look like? </strong></p>
        <p>The candidate process can vary a bit between roles, to ensure the interview experience fully assesses the needs of the role. Typically, you can expect something like this:</p>
        <ul>
            <li>After you submit your application, if the role looks like a good match to your skill set, a recruiter will reach out to schedule a phone interview.</li>
            <li>You will then progress to a hiring manager interview (conducted via Zoom/phone/in-person) or a job-relevant assessment.</li>
            <li>After that, you will typically participate in a panel interview via Zoom/in-person where you will get to meet some of the team members you would be working with. In some processes, a case study may also be required at this step.</li>
            <li>Post panel interview, a decision will be made and the recruiter will follow up with you.</li>
        </ul>
        <p><br></p>
        <p><strong>How do I prepare for my interviews? </strong></p>
        <ul>
            <li>Familiarize yourself with what Toast does by taking a tour of our website and reading some of our customer testimonials.</li>
            <li>Learn about the qualities we interview for by digging into our careers site. For technical preparation, check out our Technical Interview Prep (https: //careers. Toasttab.com/technical-interview-preparation). Peruse our social channels to learn more about our culture recipe (https://careers.Toasttab.com/our-culture-recipe).</li>
            <li>Come in ready to go! Everyone does best when they are well-rested (and for some of us, caffeinated). Many of your interviews will require you to problem solve in real time, so the more awake you are, the better.</li>
            <li>Think beforehand about what you want in a new role and in a company's culture, the kinds of problems and challenges you enjoy solving and what you desire in your next team to help you thrive. It's also good to keep in mind the things you don't want.</li>
            <li>Don't forget to brainstorm about past experiences that could relate to this role and come up with a few examples of projects you've worked on.</li>
            <li>What questions can we answer for you? Keep a short list of questions ready for your interviewers. You're interviewing us just as much as we're interviewing you, so we want to make sure all of your questions are answered.</li>
        </ul>
    </p>
</div>
'''

def improved_why_join_us_extraction(html):
    print("=== IMPROVED WHY JOIN US EXTRACTION ===")
    print("Input HTML:")
    print(html[:200] + "...")
    
    soup = BeautifulSoup(html, 'html.parser')
    
    # Old method (current implementation before fix)
    paragraphs = soup.find_all('p')
    why_us_text = []
    for p in paragraphs:
        text = p.get_text().strip()
        if text and text not in ['\n', '', '<br>']:  # Skip empty paragraphs
            why_us_text.append(text)
    
    old_result = ' '.join(why_us_text)
    print(f"\nOld method result: {old_result[:200]}...")
    print(f"Length: {len(old_result)}")
    
    # New method (after fix)
    main_content = soup.find('div', class_='profile-content')
    if main_content:
        # Get text content directly, removing extra whitespace
        text = main_content.get_text(separator=' ', strip=True)
        # Clean up multiple spaces and newlines
        new_result = re.sub(r'\s+', ' ', text)
        print(f"\nNew method result: {new_result[:200]}...")
        print(f"Length: {len(new_result)}")


def improved_benefits_extraction(html):
    print("\n=== IMPROVED BENEFITS EXTRACTION ===")
    print("Input HTML:")
    print(html[:200] + "...")
    
    soup = BeautifulSoup(html, 'html.parser')
    
    # Old method (current implementation before fix)
    benefit_spans = soup.find_all('span')
    benefits = []
    for span in benefit_spans:
        text = span.get_text().strip()
        if text and '•' not in text and text != '':  # Skip the bullet separator and empty text
            benefits.append(text)
    
    print(f"\nOld method result: {benefits}")
    print(f"Count: {len(benefits)}")
    
    # New method (improved)
    p_tag = soup.find('p')
    if p_tag:
        # Extract all spans that don't contain the bullet
        spans = p_tag.find_all('span')
        clean_benefits = []
        for span in spans:
            text = span.get_text().strip()
            if text and text != '•':  # Only add if it's not a bullet
                clean_benefits.append(text)
        print(f"\nNew method result: {clean_benefits}")
        print(f"Count: {len(clean_benefits)}")


def improved_interview_process_extraction(html):
    print("\n=== IMPROVED INTERVIEW PROCESS EXTRACTION ===")
    print("Input HTML:")
    print(html[:200] + "...")
    
    soup = BeautifulSoup(html, 'html.parser')
    
    # Old method
    old_result = soup.get_text().strip()
    print(f"\nOld method result: {old_result[:200]}...")
    print(f"Length: {len(old_result)}")
    
    # New method - remove extra whitespace and clean up
    clean_result = ' '.join(old_result.split())
    print(f"\nNew method result: {clean_result[:200]}...")
    print(f"Length: {len(clean_result)}")


def test_fixed_functions():
    print("=== TESTING FIXED FUNCTIONS FROM TRANSFORMERS.PY ===")
    from core.scraper.instahyre.transformers import extract_why_join_us, extract_company_description
    
    # Test why_join_us extraction
    result = extract_why_join_us(why_us_html)
    print(f"\nFixed why_join_us result: {result[:300]}...")
    print(f"Length: {len(result)}")
    
    # Test company_description extraction
    result2 = extract_company_description(why_us_html)  # Using same HTML for testing
    print(f"\nFixed company_description result: {result2[:300]}...")
    print(f"Length: {len(result2)}")


if __name__ == "__main__":
    improved_why_join_us_extraction(why_us_html)
    improved_benefits_extraction(benefits_html)
    improved_interview_process_extraction(interview_process_html)
    test_fixed_functions()
