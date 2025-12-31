# Local AI Coding Agent - Examples

## Basic Usage Examples

### 1. File Operations

**Create a new Python file:**
```
You: Create a Python file called hello.py that prints "Hello, World!"

Agent: I'll create that file for you.
[Creates hello.py with the code]
✅ Created hello.py
```

**Read and modify a file:**
```
You: Read config.json and add a new field "debug": true

Agent: I'll read the file, modify it, and write it back.
[Reads config.json, adds the field, writes back]
✅ Updated config.json
```

### 2. Code Generation

**Generate a web server:**
```
You: Create a FastAPI web server with user authentication

Agent: I'll create a complete FastAPI application with authentication.

Plan:
1. Create main.py with FastAPI app
2. Create auth.py with authentication logic
3. Create models.py for data models
4. Create requirements.txt

[Agent executes each step]
```

**Generate tests:**
```
You: Create pytest tests for the calculate_total function in utils.py

Agent: I'll analyze the function and create comprehensive tests.
[Reads utils.py, creates test_utils.py with multiple test cases]
```

### 3. Code Refactoring

**Refactor to async:**
```
You: Refactor the database.py file to use async/await

Agent: I'll convert the synchronous database operations to async.
[Reads file, creates patch with async modifications, applies patch]
✅ Refactored database.py to use async/await
```

**Extract function:**
```
You: Extract the validation logic from process_user_data into a separate function

Agent: I'll extract the validation logic into a new function.
[Creates patch that extracts and reorganizes code]
```

### 4. Codebase Search

**Find implementations:**
```
You: Find all classes that implement the Repository pattern

Agent: I'll search for Repository implementations.
[Uses semantic search and grep to find relevant classes]

Found 5 implementations:
1. UserRepository in models/user.py
2. ProductRepository in models/product.py
...
```

**Find TODOs:**
```
You: List all TODO comments in the project

Agent: I'll search for TODO comments.
[Uses grep_search]

Found 12 TODOs:
- src/api.py:45 - TODO: Add rate limiting
- src/db.py:120 - TODO: Implement connection pooling
...
```

### 5. Git Operations

**Create a commit:**
```
You: Stage all Python files and commit with message "Add user authentication"

Agent: I'll stage the Python files and create a commit.
[Uses git_status, stages files, creates commit]
✅ Created commit abc1234: Add user authentication
```

**Review changes:**
```
You: Show me what changed in the last commit

Agent: I'll show you the diff from the last commit.
[Uses git_diff and git_log]
```

### 6. Code Execution

**Run Python code:**
```
You: Run this code and show me the output:
```python
for i in range(5):
    print(f"Number: {i}")
```

Agent: I'll execute that Python code.
[Runs code using run_python tool]

Output:
Number: 0
Number: 1
Number: 2
Number: 3
Number: 4
```

**Test a script:**
```
You: Run the data_processor.py script with test data

Agent: I'll execute the script.
[Uses run_command to execute script]
```

### 7. Complex Multi-Step Tasks

**Setup new project:**
```
You: Set up a new React + TypeScript project with Tailwind CSS

Agent: I'll set up a complete React project for you.

Plan:
1. Create project structure
2. Initialize package.json
3. Install dependencies
4. Configure TypeScript
5. Set up Tailwind CSS
6. Create example components

[Agent executes each step, creating files and running commands]
✅ Project setup complete!
```

**Migrate database:**
```
You: Create a migration script to add a "created_at" column to all tables

Agent: I'll analyze your database schema and create migration scripts.
[Searches for models, generates migration SQL, creates migration file]
```

### 8. Debugging

**Find bug:**
```
You: The login function is failing. Can you help me debug it?

Agent: I'll analyze the login function and related code.
[Reads login function, finds related code, identifies issue]

I found the issue: The password comparison is using == instead of a secure comparison.
Here's the fix:
[Creates patch to fix the issue]
```

**Add logging:**
```
You: Add debug logging to the payment processing function

Agent: I'll add comprehensive logging.
[Reads function, creates patch with logging statements]
```

### 9. Documentation

**Generate docstrings:**
```
You: Add docstrings to all functions in api.py

Agent: I'll add comprehensive docstrings.
[Reads file, generates docstrings for each function, applies patch]
```

**Create README:**
```
You: Create a README for this project explaining how to install and use it

Agent: I'll analyze your project and create a comprehensive README.
[Examines project structure, dependencies, creates README.md]
```

### 10. Code Review

**Review code:**
```
You: Review the changes in auth.py and suggest improvements

Agent: I'll review the code for best practices and potential issues.

Review findings:
1. ✅ Good: Using password hashing
2. ⚠️  Consider: Add rate limiting to prevent brute force
3. ⚠️  Consider: Add input validation for email format
4. 🐛 Issue: Missing error handling for database connection

Would you like me to implement these improvements?
```

## Advanced Workflows

### Workflow 1: Feature Implementation

```
You: Implement a user profile page with avatar upload

Agent: I'll implement this feature step by step.

Step 1: Create profile model
[Creates models/profile.py]

Step 2: Create API endpoints
[Creates api/profile.py with GET/PUT endpoints]

Step 3: Add file upload handling
[Implements avatar upload with validation]

Step 4: Create frontend component
[Creates ProfilePage.tsx]

Step 5: Add tests
[Creates test_profile.py]

✅ Feature implementation complete!
```

### Workflow 2: Performance Optimization

```
You: Optimize the slow database queries in reports.py

Agent: I'll analyze and optimize the queries.

Analysis:
- Found N+1 query problem in get_user_reports
- Missing database indexes on frequently queried columns
- Inefficient data loading

Optimizations:
1. Add select_related to reduce queries
2. Create database indexes
3. Implement query result caching

[Applies optimizations]
✅ Queries optimized - estimated 10x performance improvement
```

### Workflow 3: Security Audit

```
You: Audit the authentication system for security issues

Agent: I'll perform a security audit.

Findings:
1. 🔴 Critical: Passwords stored without salt
2. 🟡 Medium: No rate limiting on login endpoint
3. 🟡 Medium: Session tokens don't expire
4. 🟢 Low: Consider adding 2FA support

Would you like me to fix the critical and medium issues?
```

## Tips for Best Results

1. **Be specific:** "Create a REST API with authentication" is better than "make an API"

2. **Provide context:** "Refactor the payment processing in checkout.py to handle retries" gives the agent clear direction

3. **Break down complex tasks:** For very large tasks, break them into smaller requests

4. **Use the index:** Run `/index` to enable semantic search for better code understanding

5. **Review changes:** Always review generated code before committing

6. **Iterate:** If the first result isn't perfect, ask for modifications

## Common Patterns

### Pattern: Explain then Modify
```
You: Explain how the caching system works in cache.py
[Agent explains]

You: Now modify it to use Redis instead of in-memory cache
[Agent implements changes]
```

### Pattern: Search then Refactor
```
You: Find all functions that use the old API client
[Agent searches]

You: Update them to use the new API client
[Agent refactors each function]
```

### Pattern: Generate then Test
```
You: Create a function to validate email addresses
[Agent creates function]

You: Now create comprehensive tests for it
[Agent creates test suite]
```
