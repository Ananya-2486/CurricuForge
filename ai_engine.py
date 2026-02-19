import json
from typing import Any, Dict, List

import requests

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3"
ALLOWED_LEVELS = {"Diploma", "BTech", "Masters", "Certification"}


class OllamaError(Exception):
    def __init__(self, message: str, kind: str = "unknown"):
        super().__init__(message)
        self.kind = kind


def _extract_json_object(text: str) -> Dict[str, Any]:
    if not text:
        return {}

    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.replace("```json", "").replace("```", "").strip()

    try:
        payload = json.loads(cleaned)
        if isinstance(payload, dict):
            return payload
    except json.JSONDecodeError:
        pass

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1 or end <= start:
        return {}

    try:
        payload = json.loads(cleaned[start : end + 1])
        return payload if isinstance(payload, dict) else {}
    except json.JSONDecodeError:
        return {}


def _normalize_list(items: Any, min_len: int, max_len: int, fallback_items: List[str]) -> List[str]:
    normalized: List[str] = []

    if isinstance(items, list):
        for item in items:
            text = str(item).strip()
            if text:
                normalized.append(text)

    normalized = normalized[:max_len]
    for fallback in fallback_items:
        if len(normalized) >= min_len:
            break
        if fallback not in normalized:
            normalized.append(fallback)

    if not normalized:
        normalized = fallback_items[:min_len]

    return normalized


def _semester_defaults(skill: str, industry: str, semester_index: int, total_semesters: int) -> Dict[str, Any]:
    # Detect if skill is ML/AI/DS focused
    ml_keywords = ["machine learning", "ml", "artificial intelligence", "ai", "data science", "deep learning", "neural"]
    is_ml_focused = any(kw in skill.lower() for kw in ml_keywords)

    if is_ml_focused:
        # Semester-specific ML defaults following strict progression
        if semester_index == 1:
            return {
                "course_name": f"Mathematical Foundations for {skill}",
                "assessment_method": "Assignments, programming labs, quizzes, and mid-semester + end-semester examinations",
                "topics": [
                    "Linear algebra for machine learning: vectors, matrices, eigenvalues, and decompositions",
                    "Multivariate calculus, gradients, Jacobians, and optimization theory",
                    "Probability theory, distributions, expectation, and Bayes' theorem",
                    "Statistical inference, hypothesis testing, and confidence intervals",
                    "Python for scientific computing: NumPy, Pandas, and data manipulation",
                    "Algorithm design and complexity analysis for data-intensive applications",
                ],
                "outcomes": [
                    "Apply linear algebra and calculus to formulate and solve ML optimization problems",
                    "Implement probabilistic models and statistical inference in Python",
                    "Manipulate and analyze large datasets using scientific computing libraries",
                    "Evaluate algorithmic complexity and select appropriate data structures for ML tasks",
                ],
            }
        elif semester_index == 2:
            return {
                "course_name": f"Core {skill} Theory and Classical Algorithms",
                "assessment_method": "Theory assignments, algorithm implementation projects, mid-semester test, and final examination",
                "topics": [
                    "Supervised learning theory: regression, classification, and loss functions",
                    "Gradient-based optimization: batch, stochastic, and mini-batch descent methods",
                    "Generalization theory: bias-variance trade-off, PAC learning, and VC dimension",
                    "Linear models: ordinary least squares, ridge regression, and logistic regression",
                    "Kernel methods and support vector machines for nonlinear classification",
                    "Model evaluation metrics, cross-validation, and statistical hypothesis testing",
                ],
                "outcomes": [
                    "Derive and analyze theoretical foundations of supervised learning algorithms",
                    "Design objective functions and optimization strategies for learning problems",
                    "Implement classical ML algorithms from mathematical specifications",
                    "Evaluate and compare model performance using rigorous statistical methods",
                ],
            }
        elif semester_index == 3:
            return {
                "course_name": f"Advanced Learning Algorithms and Ensemble Methods",
                "assessment_method": "Programming projects, model implementation tasks, comparative analysis report, and end-semester practical examination",
                "topics": [
                    "Decision trees: entropy, information gain, CART, and pruning strategies",
                    "Ensemble learning: bagging, random forests, and boosting algorithms",
                    "Gradient boosting machines: XGBoost, LightGBM, and CatBoost frameworks",
                    "Unsupervised learning: k-means, hierarchical clustering, and DBSCAN",
                    "Dimensionality reduction: PCA, t-SNE, and autoencoders",
                    "Feature engineering, selection methods, and preprocessing pipelines",
                ],
                "outcomes": [
                    "Implement tree-based algorithms and ensemble methods for structured data",
                    "Apply unsupervised learning techniques for data exploration and clustering",
                    "Design feature engineering pipelines to improve model performance",
                    "Conduct empirical comparisons of multiple learning algorithms on benchmark datasets",
                ],
            }
        elif semester_index == 4:
            return {
                "course_name": f"Deep Neural Networks and Modern Architectures",
                "assessment_method": "Neural network implementation projects, architecture design assignments, research paper presentation, and final examination",
                "topics": [
                    "Feedforward networks: backpropagation, activation functions, and weight initialization",
                    "Convolutional neural networks: convolution operations, pooling, and CNN architectures",
                    "Recurrent networks: LSTMs, GRUs, and sequence modeling techniques",
                    "Attention mechanisms and Transformer architectures for NLP and vision",
                    "Regularization strategies: dropout, batch normalization, and weight decay",
                    "Transfer learning, fine-tuning, and pre-trained foundation models",
                ],
                "outcomes": [
                    "Design and train deep neural networks using modern frameworks (PyTorch/TensorFlow)",
                    "Implement convolutional and recurrent architectures for vision and sequence tasks",
                    "Apply attention mechanisms and Transformers to complex modeling problems",
                    "Leverage transfer learning to accelerate training on domain-specific datasets",
                ],
            }
        elif semester_index == 5:
            return {
                "course_name": f"Applied {skill} for {industry} Applications",
                "assessment_method": "Industry case study projects, deployment demonstrations, scalability analysis, and end-semester technical presentation",
                "topics": [
                    "Natural language processing: tokenization, embeddings, and transformer-based language models",
                    "Computer vision: object detection, semantic segmentation, and image generation",
                    "Recommender systems: collaborative filtering, content-based methods, and neural recommendations",
                    "Time series forecasting: ARIMA, Prophet, and deep learning for temporal data",
                    "Anomaly detection and outlier analysis in high-dimensional data",
                    f"Domain-specific ML applications in {industry}: use cases and deployment patterns",
                ],
                "outcomes": [
                    "Develop NLP and computer vision solutions for industry-specific problems",
                    "Build and evaluate recommender systems for personalization tasks",
                    "Apply time series and anomaly detection methods to real-world data streams",
                    "Design ML solutions aligned with business objectives and operational constraints",
                ],
            }
        else:  # semester_index >= 6
            return {
                "course_name": f"MLOps, Production Systems, and Responsible {skill}",
                "assessment_method": "Full pipeline deployment project, scalability testing, ethics case study, and comprehensive final viva",
                "topics": [
                    "End-to-end ML pipelines: data versioning, experiment tracking, and model registry",
                    "Model deployment architectures: REST APIs, batch inference, and real-time serving",
                    "Distributed training and inference: data/model parallelism and cloud ML platforms",
                    "Model monitoring: drift detection, performance degradation, and retraining triggers",
                    "Interpretability and explainability: SHAP, LIME, and attention visualization",
                    "Fairness, bias auditing, privacy-preserving ML, and AI ethics frameworks",
                ],
                "outcomes": [
                    "Deploy production-grade ML systems with automated pipelines and monitoring",
                    "Scale training and inference using distributed computing infrastructure",
                    "Evaluate ML models for fairness, interpretability, and ethical implications",
                    "Apply MLOps best practices for reproducibility and maintainability",
                ],
            }

    # Default fallback for non-ML skills (web/software development focused defaults)
    # Make each semester distinct
    if semester_index == 1:
        return {
            "course_name": f"Foundations of Programming and {skill}",
            "assessment_method": "Continuous assessment, hands-on labs, and end-semester practical examination",
            "topics": [
                "Programming fundamentals: variables, data types, control structures, and functions",
                "Object-oriented programming concepts and design patterns",
                "Data structures: arrays, lists, stacks, queues, trees, and hash tables",
                "Algorithm analysis and computational complexity basics",
                "Version control workflows with Git, branching, and collaboration",
                f"Problem-solving methodologies relevant to {industry}",
            ],
            "outcomes": [
                "Develop structured programs using fundamental programming constructs",
                "Apply object-oriented design principles to modular software development",
                "Implement and analyze common data structures and algorithms",
                "Utilize version control systems for collaborative software development",
            ],
        }
    elif semester_index == 2:
        return {
            "course_name": f"Core {skill} Technologies and Architecture",
            "assessment_method": "Theory assignments, practical labs, mid-semester test, and project evaluation",
            "topics": [
                f"Core technologies and frameworks used in {skill}",
                "Software architecture patterns and system design principles",
                "Client-server architecture and communication protocols",
                "Database fundamentals: relational models, SQL, and data normalization",
                "API design principles and RESTful architecture",
                f"Security basics: authentication, authorization, and data protection in {industry}",
            ],
            "outcomes": [
                "Design software systems using appropriate architectural patterns",
                "Implement database schemas and perform complex queries",
                "Build and consume APIs following industry standards",
                "Apply basic security principles to protect applications and data",
            ],
        }
    elif semester_index == 3:
        return {
            "course_name": f"Advanced {skill} Development and Integration",
            "assessment_method": "Project-based assignments, code reviews, and mid-semester + final practical evaluation",
            "topics": [
                f"Advanced frameworks and libraries for {skill} development",
                "State management and data flow in complex applications",
                "Testing strategies: unit testing, integration testing, and test automation",
                "Performance optimization and profiling techniques",
                "Asynchronous programming and concurrency patterns",
                f"Integration with third-party services and APIs in {industry}",
            ],
            "outcomes": [
                "Develop complex applications using advanced frameworks and patterns",
                "Implement comprehensive testing strategies to ensure code quality",
                "Optimize application performance using profiling and best practices",
                "Integrate multiple services and APIs into cohesive systems",
            ],
        }
    elif semester_index == 4:
        return {
            "course_name": f"Specialized Topics in {skill}",
            "assessment_method": "Specialized project implementations, technical presentations, and evaluation",
            "topics": [
                f"Domain-specific techniques and advanced concepts in {skill}",
                "Real-time systems and event-driven architectures",
                "Microservices architecture and distributed systems fundamentals",
                "Message queues, caching strategies, and scalability patterns",
                "Advanced database techniques: NoSQL, indexing, and query optimization",
                f"Industry-specific standards and compliance requirements for {industry}",
            ],
            "outcomes": [
                "Implement specialized solutions for domain-specific challenges",
                "Design and develop distributed systems using microservices architecture",
                "Apply caching and optimization strategies for scalable applications",
                "Ensure compliance with industry standards and regulatory requirements",
            ],
        }
    elif semester_index == 5:
        return {
            "course_name": f"Production {skill} and Industry Applications",
            "assessment_method": "Industry simulation project, deployment demonstrations, and technical evaluation",
            "topics": [
                "Cloud platforms and infrastructure: deployment strategies and managed services",
                "Containerization with Docker and orchestration fundamentals",
                "CI/CD pipelines: automated testing, building, and deployment",
                "Monitoring, logging, and observability in production systems",
                "DevOps practices and infrastructure as code",
                f"Real-world case studies and best practices from {industry}",
            ],
            "outcomes": [
                "Deploy and manage applications on cloud infrastructure",
                "Implement automated CI/CD pipelines for continuous delivery",
                "Monitor and maintain production systems for reliability and performance",
                "Apply DevOps principles to streamline development and operations",
            ],
        }
    else:  # semester_index >= 6
        return {
            "course_name": f"Advanced Systems, Ethics, and {skill} Capstone",
            "assessment_method": "Comprehensive capstone project, ethics analysis, technical report, and final viva",
            "topics": [
                "Advanced system architecture and large-scale application design",
                "Software project management and Agile methodologies",
                "Professional software engineering practices and team collaboration",
                "Ethics in software development: privacy, security, and societal impact",
                "Emerging technologies and future trends in {skill}",
                f"Industry readiness: portfolio development and technical communication for {industry}",
            ],
            "outcomes": [
                "Architect and deliver complete end-to-end software solutions",
                "Lead software projects using professional project management methods",
                "Evaluate ethical implications of software systems and make responsible decisions",
                "Demonstrate professional readiness through portfolio and communication skills",
            ],
        }


def call_ollama(prompt: str, timeout_seconds: int = 360) -> str:
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.2, "top_p": 0.9, "num_predict": 650},
            },
            timeout=timeout_seconds,
        )
        response.raise_for_status()
        return response.json().get("response", "").strip()
    except requests.Timeout as exc:
        raise OllamaError("AI generation timed out. Using fallback curriculum.", kind="timeout") from exc
    except requests.RequestException as exc:
        raise OllamaError("⚠ AI service not running. Please start Ollama.", kind="service") from exc
    except ValueError as exc:
        raise OllamaError("Invalid response received from Ollama.", kind="response") from exc


def format_curriculum(
    raw_output: str, skill: str, level: str, semesters: int, weekly_hours: int, industry: str
) -> Dict[str, Any]:
    parsed = _extract_json_object(raw_output)
    semester_inputs = parsed.get("semesters", []) if isinstance(parsed, dict) else []

    normalized_semesters: List[Dict[str, Any]] = []
    for index in range(semesters):
        semester_num = index + 1
        source = semester_inputs[index] if index < len(semester_inputs) and isinstance(semester_inputs[index], dict) else {}
        defaults = _semester_defaults(skill, industry, semester_num, semesters)

        source_course_name = source.get("course_name") or source.get("course_title")
        course_name = str(source_course_name or "").strip() or defaults["course_name"]
        assessment_method = str(source.get("assessment_method", "")).strip() or defaults["assessment_method"]
        topics = _normalize_list(source.get("topics", []), 5, 5, defaults["topics"][:5])
        outcomes = _normalize_list(source.get("learning_outcomes", []), 4, 4, defaults["outcomes"][:4])

        normalized_semesters.append(
            {
                "semester": semester_num,
                "course_name": course_name,
                "credits": 4,
                "weekly_hours": weekly_hours,
                "assessment_method": assessment_method,
                "topics": topics,
                "learning_outcomes": outcomes,
            }
        )

    capstone_input = parsed.get("capstone", {}) if isinstance(parsed, dict) else {}
    
    # Detect domain for appropriate capstone defaults
    ml_keywords = ["machine learning", "ml", "artificial intelligence", "ai", "data science", "deep learning", "neural"]
    is_ml_focused = any(kw in skill.lower() for kw in ml_keywords)
    
    if is_ml_focused:
        default_capstone_title = f"Production ML System for {industry}"
        default_capstone_description = f"Build and deploy a predictive ML system for {industry} using {skill}. Includes data pipeline, model training, and production deployment."
        default_skills = [
            "End-to-end ML pipeline implementation",
            "Model training and hyperparameter optimization",
            "Production deployment with monitoring",
            "Fairness and bias evaluation",
            "Technical documentation",
        ]
    else:
        default_capstone_title = f"Production {skill} Solution for {industry}"
        default_capstone_description = f"Build and deploy a scalable {skill} solution for {industry}. Includes architecture, testing, deployment, and monitoring."
        default_skills = [
            f"End-to-end {skill} implementation",
            "System design and architecture",
            "Testing and quality assurance",
            "Deployment and monitoring",
            "Technical documentation",
        ]
    
    capstone = {
        "title": str(capstone_input.get("title", "")).strip() or default_capstone_title,
        "description": str(capstone_input.get("description", "")).strip() or default_capstone_description,
        "key_skills_gained": _normalize_list(
            capstone_input.get("key_skills_gained", []),
            5,
            5,
            default_skills,
        ),
        "deliverables": _normalize_list(
            capstone_input.get("deliverables", []),
            4,
            4,
            [
                "System architecture documentation",
                "Source code with test coverage",
                "Deployed solution with documentation",
                "Technical report and presentation",
            ],
        ),
    }

    industry_readiness_summary = str(parsed.get("industry_readiness_summary", "")).strip() if isinstance(parsed, dict) else ""
    if not industry_readiness_summary:
        if is_ml_focused:
            industry_readiness_summary = (
                f"Prepares learners for ML Engineer, Data Scientist, and Applied AI roles in {industry} "
                f"through hands-on training in ML algorithms, deep learning, and production deployment."
            )
        else:
            industry_readiness_summary = (
                f"Prepares learners for professional {skill} roles in {industry} through practical training "
                f"in system design, development, testing, and deployment."
            )

    return {
        "overview_title": f"Curriculum Overview – {level} in {skill}",
        "semesters": normalized_semesters,
        "capstone": capstone,
        "industry_readiness_summary": industry_readiness_summary,
    }


def generate_curriculum(skill: str, level: str, semesters: int, weekly_hours: int, industry: str) -> Dict[str, Any]:
    if level not in ALLOWED_LEVELS:
        raise ValueError("Invalid education level.")

    prompt = f"""
You are CurricuForge, an academic curriculum design expert.

Your task is to generate a COMPLETE, SEMESTER-WISE CURRICULUM based strictly on the given inputs.

IMPORTANT RULES (STRICT – DO NOT VIOLATE):

1. Follow the selected SKILL / DOMAIN exactly.
   - Do NOT introduce unrelated domains.
   - Example: If domain = Cybersecurity, do NOT teach Machine Learning or AI models.
   - If domain = Web Development (or any non-AI domain), do NOT teach Deep Learning or Data Science.

2. Respect EDUCATION LEVEL:
   - Diploma → fundamentals, practical exposure, no advanced research or complex theory
   - BTech → strong foundations + applied engineering concepts
   - Masters → advanced concepts, depth, systems, and specialization

3. Industry Focus ({industry}) should be used ONLY for:
   - Context
   - Examples
   - Case studies
   - Capstone application
   NOT as a core teaching subject unless the domain itself is AI/ML.

4. Ensure LOGICAL LEARNING PROGRESSION:
   - Early semesters → fundamentals
   - Middle semesters → core concepts
   - Final semesters → advanced applications + capstone

5. NO GENERIC OUTPUT.
   - Topics must be domain-relevant.
   - Learning outcomes must be meaningful and measurable.
   - Avoid placeholders like "Topic 1", "Outcome 1".

6. Generate ONLY the number of semesters requested.
   - Do NOT mention extra semesters.

---

INPUT PARAMETERS:
- Skill / Domain: {skill}
- Education Level: {level}
- Number of Semesters: {semesters}
- Weekly Hours: {weekly_hours}
- Industry Focus: {industry}

---

OUTPUT FORMAT (STRICT):

Return ONLY valid JSON in this exact structure:

{{{{
  "semesters": [
    {{{{
      "course_name": "Clear course title specific to {skill}",
      "credits": 4,
      "weekly_hours": {weekly_hours},
      "assessment_method": "Appropriate assessment method for {level}",
      "topics": [
        "Domain-specific topic 1 with clear educational description",
        "Domain-specific topic 2 with clear educational description",
        "Domain-specific topic 3 with clear educational description",
        "Domain-specific topic 4 with clear educational description",
        "Domain-specific topic 5 with clear educational description"
      ],
      "learning_outcomes": [
        "Measurable outcome 1 starting with action verb",
        "Measurable outcome 2 starting with action verb",
        "Measurable outcome 3 starting with action verb",
        "Measurable outcome 4 starting with action verb"
      ]
    }}}}
  ],
  "capstone": {{{{
    "title": "Real-world capstone project title for {skill}",
    "description": "2-3 sentence description of capstone project aligned to {skill} domain and {industry} context",
    "key_skills_gained": [
      "Concrete skill 1",
      "Concrete skill 2",
      "Concrete skill 3",
      "Concrete skill 4",
      "Concrete skill 5"
    ],
    "deliverables": [
      "Deliverable 1",
      "Deliverable 2",
      "Deliverable 3",
      "Deliverable 4"
    ]
  }}}},
  "industry_readiness_summary": "3-4 sentences explaining job readiness and academic value for {skill} roles in {industry}"
}}}}

---

QUALITY BAR:
The output must be suitable for:
- University syllabus approval
- Hackathon judging
- Student understanding
- Institutional PDF publication

DO NOT explain your reasoning.
DO NOT include system messages.
ONLY output valid JSON.

Generate EXACTLY {semesters} semesters. Each with EXACTLY 5 topics and EXACTLY 4 outcomes.
""".strip()

    raw_output = call_ollama(prompt)
    structured = format_curriculum(raw_output, skill, level, semesters, weekly_hours, industry)
    return {"raw": raw_output, "structured": structured}


def build_fallback_curriculum(skill: str, level: str, semesters: int, weekly_hours: int, industry: str) -> Dict[str, Any]:
    semesters_data: List[Dict[str, Any]] = []
    for index in range(semesters):
        semester_num = index + 1
        defaults = _semester_defaults(skill, industry, semester_num, semesters)
        semesters_data.append(
            {
                "semester": semester_num,
                "course_name": defaults["course_name"],
                "credits": 4,
                "weekly_hours": weekly_hours,
                "assessment_method": defaults["assessment_method"],
                "topics": defaults["topics"],
                "learning_outcomes": defaults["outcomes"],
            }
        )

    # Detect domain for appropriate capstone
    ml_keywords = ["machine learning", "ml", "artificial intelligence", "ai", "data science", "deep learning", "neural"]
    is_ml_focused = any(kw in skill.lower() for kw in ml_keywords)

    if is_ml_focused:
        capstone = {
            "title": f"Production Predictive ML System for {industry}",
            "description": f"Build and deploy a complete predictive ML system for {industry}. Includes data pipeline, model training, REST API deployment, and monitoring dashboard.",
            "key_skills_gained": [
                "End-to-end ML pipeline engineering",
                "Model training and optimization",
                "Production deployment with monitoring",
                "Fairness and bias evaluation",
                "Technical documentation",
            ],
            "deliverables": [
                "ML codebase with experiment tracking",
                "Deployed model with REST API",
                "Performance evaluation report",
                "Technical presentation",
            ],
        }
    else:
        capstone = {
            "title": f"Production {skill} Solution for {industry}",
            "description": f"Build and deploy a scalable {skill} solution for {industry}. Includes architecture, automated testing, deployment pipelines, and monitoring.",
            "key_skills_gained": [
                f"End-to-end {skill} engineering",
                "System architecture and design",
                "Testing and quality assurance",
                "Deployment automation",
                "Technical documentation",
            ],
            "deliverables": [
                "System architecture documentation",
                "Source code with test coverage",
                "Deployed application with runbooks",
                "Technical presentation",
            ],
        }

    # Domain-specific industry readiness summary
    if is_ml_focused:
        industry_readiness_summary = (
            f"Prepares learners for ML Engineer, Data Scientist, and Applied AI roles in {industry} "
            f"through hands-on ML training and production deployment experience."
        )
    else:
        industry_readiness_summary = (
            f"Prepares learners for {skill} roles in {industry} through practical training "
            f"in system design, development, testing, and deployment."
        )

    return {
        "overview_title": f"Curriculum Overview – {level} in {skill}",
        "semesters": semesters_data,
        "capstone": capstone,
        "industry_readiness_summary": industry_readiness_summary,
    }
