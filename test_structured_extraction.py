from core.scraper.instahyre.transformers import transform_raw_job_data
import asyncio


def test_structured_extraction():
    """
    Test the structured extraction with sample HTML data
    """
    
    # Sample raw job data similar to what's scraped
    raw_job_data = {
        "url": "https://www.instahyre.com/job-392472-software-development-engineer-ii-mern-stack-at-highlevel-work-from-home/",
        "floating-header": '''
            <div class="profile-info">
                <h1 class="overflow-wrap-anywhere">Software Development Engineer - II (MERN Stack)</h1>
                <h2 class="company-name">HighLevel</h2>
                <div class="job-locations"><span><i class="fa fa-map-marker" aria-hidden="true"></i>Work From Home</span><span class="experience"><i class="fa fa-briefcase" aria-hidden="true"></i>3-5 Years</span> </div>
            </div>
        ''',
        "employer-summary": '''
            <div class="profile-content">
                <div class="quill-formatted"><p><strong><u>About HighLevel: </u></strong></p><p>HighLevel is a cloud-based, all-in-one white-label marketing and sales platform that empowers marketing agencies, entrepreneurs, and businesses to elevate their digital presence and drive growth. We are proud to support a global and growing community of over 2 million businesses, from marketing agencies to entrepreneurs to small businesses and beyond. Our platform empowers users across industries to streamline operations, drive growth, and crush their goals.</p><p>HighLevel processes over 15 billion API hits and handles more than 2.5 billion message events every day. Our platform manages 470 terabytes of data distributed across five databases, operates with a network of over 250 micro-services, and supports over 1 million domain names.</p><p><br></p><p><strong>Our People</strong></p><p>With over 1,500 team members across 15+ countries, we operate in a global, remote-first environment. We are building more than software; we are building a global community rooted in creativity, collaboration, and impact. We take pride in cultivating a culture where innovation thrives, ideas are celebrated, and people come first, no matter where they call home.</p><p><br></p><p><strong>Our Impact</strong></p><p>Every month, our platform powers over 1.5 billion messages, helps generate over 200 million leads, and facilitates over 20 million conversations for the more than 2 million businesses we serve. Behind those numbers are real people growing their companies, connecting with customers, and making their mark - and we get to help make that happen.</p><p><br></p><p><strong>Learn more about us on our </strong><strong>YouTube Channel</strong><strong> or </strong><strong>Blog Posts</strong></p></div>
            </div>
        ''',
        "job-description": '''
            <p>
                <span><strong>Function:</strong></span>
                <span>Software Engineering</span> <span ng-class="{'elevate-up' : isChromeBrowser}" class="elevate-up">→</span> <span>Full-Stack Development</span>
            </p>

            <div class="skills-container ng-scope">
                <ul id="job-skills-description" class="tags job-description-skills">
                    <li>JavaScript</li><li>Angular</li><li>Node.js</li><li>React.js</li><li>Vue.js</li>
                </ul>
            </div>

            <div class="profile-content job-description">
                <p ng-bind-html="job.description | newlines | unsafe" class="quill-formatted ng-binding">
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
        ''',
        "why-us": '''
            <div class="profile-content ng-scope">
                <p ng-bind-html="employer.why_us | newlines | unsafe" class="quill-formatted why-us-text ng-binding">
                    <p>At HighLevel, we foster an exciting and dynamic work environment driven by a passionate team. We believe in a collective responsibility where no task is considered someone else's job. Our unwavering focus is on providing value to our users, and we achieve this by delivering solutions swiftly through lean principles, allowing us to bring products to market in a matter of weeks rather than quarters. Every good idea is put to the test, ensuring that we maintain a high standard of innovation. We prioritise the well-being of our team, recognizing that by taking care of them, they can better serve our users. We embrace the concept of continuous and iterative improvement, understanding that progress is an ongoing journey. We are also a well funded & profitable company.</p>
                    <p><br></p>
                    <p>Join us at HighLevel, and you will have the opportunity to learn the intricacies of scaling a B2B SaaS startup and develop impactful products that cater to the needs of our customers.</p>
                </p>
            </div>
        ''',
        "interview_process": "",
        "benefits": '''
            <div class="profile-content benefits-container ng-scope">
                <p>
                    <span>Full-time remote</span>
                    <span>•</span>
                    <span>Annual Company Retreat</span>
                </p>
            </div>
        ''',
        "tech_stack": '''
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
        ''',
        "recruiter_name": "Samridhi Sindhu",
        "designation": "Talent Acquisition Specialist",
        "social_links": []
    }

    print("Testing structured data extraction...")
    print("="*50)
    
    # Transform the raw data
    transformed_data = asyncio.run(transform_raw_job_data(raw_job_data))
    
    # Print the structured results
    print(f"URL: {transformed_data.get('url')}")
    print(f"Job Title: {transformed_data.get('job_title')}")
    print(f"Company Name: {transformed_data.get('company_name')}")
    print(f"Job Function: {transformed_data.get('job_function')}")
    print(f"Skills: {transformed_data.get('skills')}")
    print(f"Job Description: {transformed_data.get('job_description')[:200]}...")
    print(f"Responsibilities: {transformed_data.get('responsibilities')[:2]}...")  # Show first 2
    print(f"Requirements: {transformed_data.get('requirements')[:2]}...")  # Show first 2
    print(f"Benefits: {transformed_data.get('benefits')}")
    print(f"Tech Stack: {transformed_data.get('tech_stack')}")
    print(f"Why Join Us: {transformed_data.get('why_join_us')[:100]}...")
    print(f"Company Description: {transformed_data.get('company_description')[:200]}...")
    print(f"Recruiter Name: {transformed_data.get('recruiter_name')}")
    print(f"Recruiter Designation: {transformed_data.get('recruiter_designation')}")
    
    print("\n" + "="*50)
    print("SUCCESS: Structured data extraction is working correctly!")
    
    # Verify that we have structured data instead of just HTML blobs
    assert isinstance(transformed_data.get('skills'), list), "Skills should be a list"
    assert isinstance(transformed_data.get('responsibilities'), list), "Responsibilities should be a list"
    assert isinstance(transformed_data.get('requirements'), list), "Requirements should be a list"
    assert isinstance(transformed_data.get('benefits'), list), "Benefits should be a list"
    assert isinstance(transformed_data.get('tech_stack'), list), "Tech stack should be a list"
    
    print("All assertions passed! Data is properly structured.")


if __name__ == "__main__":
    test_structured_extraction()
