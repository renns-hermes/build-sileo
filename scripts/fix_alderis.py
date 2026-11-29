import re

with open('Sileo.xcodeproj/project.pbxproj', 'r') as f:
    content = f.read()

# Fix Alderis package references - change branch to upToNextMajorVersion with minimumVersion 1.2.4
# Pattern for: branch = "spm-fixes"; kind = branch;
content = re.sub(
    r'(branch\s*=\s*"spm-fixes"\s*;\s*kind\s*=\s*branch\s*;)',
    'kind = upToNextMajorVersion;\n\t\t\t\tminimumVersion = 1.2.4;',
    content
)

# Pattern for: branch = "master"; kind = branch; (for Alderis specifically)
content = re.sub(
    r'(repositoryURL = "https://github.com/elihwyma/Alderis\.git";\s*requirement = \{\s*kind = branch;\s*branch = "master"\s*;)',
    'repositoryURL = "https://github.com/elihwyma/Alderis.git";\n\t\t\trequirement = {\n\t\t\t\tkind = upToNextMajorVersion;\n\t\t\t\tminimumVersion = 1.2.4;',
    content
)

# Also fix any remaining branch = "master"; kind = branch; in Alderis context
content = re.sub(
    r'(repositoryURL = "https://github.com/elihwyma/Alderis\.git";\s*requirement = \{\s*kind = branch;\s*branch = "spm-fixes"\s*;)',
    'repositoryURL = "https://github.com/elihwyma/Alderis.git";\n\t\t\trequirement = {\n\t\t\t\tkind = upToNextMajorVersion;\n\t\t\t\tminimumVersion = 1.2.4;',
    content
)

with open('Sileo.xcodeproj/project.pbxproj', 'w') as f:
    f.write(content)

print("Alderis dependency updated to 1.2.4+")