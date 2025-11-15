import re
from bs4 import BeautifulSoup


def analyze_job_description_html():
    """
    Analyze the HTML structure from the sample data to identify extractable elements
    """
    
    # Sample HTML from the terminal output
    job_description_html = '''
    <p>
        <span><strong>Function:</strong></span>
        <span>Software Engineering</span> 
        <span class="elevate-up">→</span> 
        <span>Full-Stack Development</span>
    </p>

    <div class="skills-container ng-scope">
        <ul id="job-skills-description" class="tags job-description-skills">
            <li>JavaScript</li>
            <li>Angular</li>
            <li>Node.js</li>
            <li>React.js</li>
            <li>Vue.js</li>
        </ul>
    </div>

    <div class="profile-content job-description">
        <p class="quill-formatted ng-binding">
            <p>We are looking for an experienced software engineer with strong technical and communication skills who has developed full-stack web apps, created solid APIs, and beautiful interfaces for consuming them in user-friendly apps. Focusing on details and well-written self-documented code is essential for this position. You can expect to collaborate with a solid team of designers, product managers, developers, and testers daily. You must be experienced in building highly scalable and resilient systems that can meet our customers' needs.</p>
            <p><br></p>
            <p><strong>Responsibilities: </strong></p>
            <ul>
                <li>Create new reporting features and improve the existing functionalities.</li>
                <li>Build backend and Frontend API features and architecture.</li>
                <li>Work cross-functionally across our platform, experience, CRM, and other teams.</li>
                <li>Drive performance through benchmarking and optimization.</li>
                <li>Work with a wide range of systems, processes, and technologies to own and solve problems from end to end.</li>
                <li>Collaborate closely with our leadership team, including engineers, designers, and product managers, to build new features and products.</li>
                <li>Uphold high engineering standards and bring consistency to the many codebases and systems you will encounter.</li>
                <li>Architect and build backend and Frontend APIs and features.</li>
            </ul>
            <p><br></p>
            <p><strong>Requirements: </strong></p>
            <ul>
                <li>2+ years of experience as a full-stack software engineer.</li>
                <li>1+ years of experience with Vue.js/React.js.</li>
                <li>Proficient with various programming languages and tools, such as but not limited to JavaScript, TypeScript, Vue.js, NodeJS, and GraphQL.</li>
                <li>Experience with databases such as MySQL/PostgreSQL or MongoDB. Good to have a working knowledge of Redis and Firebase/Firestore.</li>
                <li>Must be able to work with a team and collaborate remotely.</li>
                <li>You have an entrepreneurial mindset, are eager to take on different roles when necessary, and know how to navigate a start-up environment.</li>
                <li>You are fulfilled by being a generalist working on both the frontend and backend, doing whatever it takes to solve problems and delight users, and taking pride in working on projects involving a variety of technologies and systems.</li>
                <li>Ability to stitch together many different services and processes, even if you have not worked with them before.</li>
                <li>Hold a great deal of empathy for your team and users; you are a steward of crafting great experiences.</li>
                <li>Have great communication skills and can thrive in a highly collaborative environment when working cross-functionally with many stakeholders.</li>
                <li>Driven by product quality, and innately know how to balance trade-offs with time to launch new features.</li>
                <li>A keen eye for design and a love for thinking about user flows and user experiences.Must have experience with HTML5 and CSS3.</li>
            </ul>
        </p>
    </div>
    '''

    # Tech stack HTML sample
    tech_stack_html = '''
    <div class="profile-content ng-scope">
        <ul class="tags">
            <li ng-repeat="tech in employer.tech_stack track by $index" class="ng-binding ng-scope">Node.js</li>
            <li ng-repeat="tech in employer.tech_stack track by $index" class="ng-binding ng-scope">JavaScript</li>
            <li ng-repeat="tech in employer.tech_stack track by $index" class="ng-binding ng-scope">Vue.js</li>
            <li ng-repeat="tech in employer.tech_stack track by $index" class="ng-binding ng-scope">MongoDB</li>
            <li ng-repeat="tech in employer.tech_stack track by $index" class="ng-binding ng-scope">Microservices</li>
            <li ng-repeat="tech in employer.tech_stack track by $index" class="ng-binding ng-scope">AWS/GCP</li>
        </ul>
    </div>
    '''

    # Benefits HTML sample
    benefits_html = '''
    <div class="profile-content benefits-container ng-scope">
        <p>
            <span>Full-time remote •</span>
            <span>Annual Company Retreat</span>
        </p>
    </div>
    '''

    # Why us HTML sample
    why_us_html = '''
    <div class="profile-content ng-scope">
        <p class="quill-formatted why-us-text ng-binding">
            <p>At HighLevel, we foster an exciting and dynamic work environment driven by a passionate team. We believe in a collective responsibility where no task is considered someone else's job. Our unwavering focus is on providing value to our users, and we achieve this by delivering solutions swiftly through lean principles, allowing us to bring products to market in a matter of weeks rather than quarters. Every good idea is put to the test, ensuring that we maintain a high standard of innovation. We prioritise the well-being of our team, recognizing that by taking care of them, they can better serve our users. We embrace the concept of continuous and iterative improvement, understanding that progress is an ongoing journey. We are also a well funded & profitable company.</p>
            <p><br></p>
            <p>Join us at HighLevel, and you will have the opportunity to learn the intricacies of scaling a B2B SaaS startup and develop impactful products that cater to the needs of our customers.</p>
        </p>
    </div>
    '''

    print("=== ANALYZING JOB DESCRIPTION HTML ===\n")
    
    soup = BeautifulSoup(job_description_html, 'html.parser')
    
    # Extract job function
    job_function = soup.find('span', string=re.compile(r'Software Engineering'))
    if job_function:
        function_parts = [span.get_text().strip() for span in soup.find_all('span') if 'Engineering' in span.get_text()]
        print(f"Job Function: {function_parts}")
    
    # Alternative way to get job function
    function_spans = soup.find_all('span')
    function_parts = []
    for span in function_spans:
        text = span.get_text().strip()
        if text and text not in ['→', '']:
            function_parts.append(text)
    print(f"Job Function (all spans): {function_parts}")
    
    # Extract skills/keywords
    skills_container = soup.find('div', class_='skills-container')
    if skills_container:
        skills_list = skills_container.find('ul', class_='job-description-skills')
        if skills_list:
            skills = [li.get_text().strip() for li in skills_list.find_all('li')]
            print(f"Skills: {skills}")
    
    # Extract job description text (excluding responsibilities and requirements)
    description_text = ""
    desc_paragraph = soup.find('div', class_='profile-content job-description')
    if desc_paragraph:
        p_tags = desc_paragraph.find_all('p')
        for p in p_tags:
            text = p.get_text().strip()
            if text and 'Responsibilities' not in text and 'Requirements' not in text:
                # Stop when we hit responsibilities or requirements sections
                if 'Responsibilities:' in text or 'Requirements:' in text:
                    break
                if text != '\n' and text != '':
                    description_text += text + " "
    
    print(f"Job Description: {description_text.strip()}")
    
    # Extract responsibilities
    responsibilities = []
    ul_tags = soup.find_all('ul')
    for ul in ul_tags:
        # Check if this UL contains responsibilities
        prev_sibling = ul.find_previous_sibling('p')
        if prev_sibling and 'Responsibilities:' in prev_sibling.get_text():
            responsibilities = [li.get_text().strip() for li in ul.find_all('li')]
            break
    
    print(f"Responsibilities: {responsibilities}")
    
    # Extract requirements
    requirements = []
    for ul in ul_tags:
        # Check if this UL contains requirements
        prev_sibling = ul.find_previous_sibling('p')
        if prev_sibling and 'Requirements:' in prev_sibling.get_text():
            requirements = [li.get_text().strip() for li in ul.find_all('li')]
            break
    
    print(f"Requirements: {requirements}")
    
    print("\n=== ANALYZING TECH STACK HTML ===\n")
    
    tech_soup = BeautifulSoup(tech_stack_html, 'html.parser')
    tech_list = tech_soup.find('ul', class_='tags')
    if tech_list:
        tech_stack = [li.get_text().strip() for li in tech_list.find_all('li')]
        print(f"Tech Stack: {tech_stack}")
    
    print("\n=== ANALYZING BENEFITS HTML ===\n")
    
    benefits_soup = BeautifulSoup(benefits_html, 'html.parser')
    benefit_spans = benefits_soup.find_all('span')
    benefits = []
    for span in benefit_spans:
        text = span.get_text().strip()
        if text and '•' not in text:  # Skip the bullet separator
            benefits.append(text)
    print(f"Benefits: {benefits}")
    
    print("\n=== ANALYZING WHY US HTML ===\n")
    
    why_us_soup = BeautifulSoup(why_us_html, 'html.parser')
    why_us_paragraphs = why_us_soup.find_all('p')
    why_us_text = []
    for p in why_us_paragraphs:
        text = p.get_text().strip()
        if text and text != '\n' and text != '':  # Skip empty paragraphs
            why_us_text.append(text)
    
    print(f"Why Us: {' '.join(why_us_text)}")


def analyze_floating_header_html():
    """
    Analyze the floating header HTML to extract job title, company name, and other details
    """
    floating_header_html = '''
    <div class="profile-info">
        <h1 class="overflow-wrap-anywhere">Software Development Engineer - II (MERN Stack)</h1>
        <h2 class="company-name">HighLevel</h2>
        <div class="job-locations">
            <span><i class="fa fa-map-marker" aria-hidden="true"></i>Work From Home</span>
            <span class="experience"><i class="fa fa-briefcase" aria-hidden="true"></i>3-5 Years</span>
        </div>
    </div>
    '''
    
    print("\n=== ANALYZING FLOATING HEADER HTML ===\n")
    
    soup = BeautifulSoup(floating_header_html, 'html.parser')
    
    # Extract job title
    job_title = soup.find('h1', class_='overflow-wrap-anywhere')
    if job_title:
        print(f"Job Title: {job_title.get_text().strip()}")
    
    # Extract company name
    company_name = soup.find('h2', class_='company-name')
    if company_name:
        print(f"Company Name: {company_name.get_text().strip()}")
    
    # Extract location and experience
    location_span = soup.find('span', string=re.compile(r'Work From Home|Remote|Bangalore|Pune|Mumbai|Delhi|Gurgaon|Hyderabad|Chennai'))
    if location_span:
        print(f"Location: {location_span.get_text().strip()}")
    
    experience_span = soup.find('span', class_='experience')
    if experience_span:
        # Remove the icon text and get just the experience
        experience_text = experience_span.get_text().strip()
        print(f"Experience: {experience_text}")


def analyze_employer_summary_html():
    """
    Analyze the employer summary HTML to extract company description
    """
    employer_summary_html = '''
    <div class="profile-content">
        <div class="quill-formatted">
            <p><strong><u>About HighLevel: </u></strong></p>
            <p>HighLevel is a cloud-based, all-in-one white-label marketing and sales platform that empowers marketing agencies, entrepreneurs, and businesses to elevate their digital presence and drive growth. We are proud to support a global and growing community of over 2 million businesses, from marketing agencies to entrepreneurs to small businesses and beyond. Our platform empowers users across industries to streamline operations, drive growth, and crush their goals.</p>
            <p>HighLevel processes over 15 billion API hits and handles more than 2.5 billion message events every day. Our platform manages 470 terabytes of data distributed across five databases, operates with a network of over 250 micro-services, and supports over 1 million domain names.</p>
            <p><br></p>
            <p><strong>Our People</strong></p>
            <p>With over 1,500 team members across 15+ countries, we operate in a global, remote-first environment. We are building more than software; we are building a global community rooted in creativity, collaboration, and impact. We take pride in cultivating a culture where innovation thrives, ideas are celebrated, and people come first, no matter where they call home.</p>
            <p><br></p>
            <p><strong>Our Impact</strong></p>
            <p>Every month, our platform powers over 1.5 billion messages, helps generate over 200 million leads, and facilitates over 20 million conversations for the more than 2 million businesses we serve. Behind those numbers are real people growing their companies, connecting with customers, and making their mark - and we get to help make that happen.</p>
            <p><br></p>
            <p><strong>Learn more about us on our </strong><strong>YouTube Channel</strong><strong> or </strong><strong>Blog Posts</strong></p>
        </div>
    '''
    
    print("\n=== ANALYZING EMPLOYER SUMMARY HTML ===\n")
    
    soup = BeautifulSoup(employer_summary_html, 'html.parser')
    
    # Extract company description
    paragraphs = soup.find_all('p')
    company_description = []
    for p in paragraphs:
        text = p.get_text().strip()
        if text and text != '\n' and text != '':  # Skip empty paragraphs
            company_description.append(text)
    
    print(f"Company Description: {' '.join(company_description)}")


if __name__ == "__main__":
    analyze_job_description_html()
    analyze_floating_header_html()
    analyze_employer_summary_html()
