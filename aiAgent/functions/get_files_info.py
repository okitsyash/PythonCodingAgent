import os
from google.genai import types

def get_files_info(working_directory):
    """Gets a recursive list of all files and their sizes, constrained to the working directory."""
    abs_working_dir = os.path.abspath(working_directory)
    file_info_list = []
    
    # os.walk is recursive by default
    for root, dirs, files in os.walk(abs_working_dir, topdown=True):
        # Prune common directories you don't want the agent to see
        dirs[:] = [d for d in dirs if not d.startswith('.') and d != '__pycache__']
        
        for file in files:
            # Ignore hidden files
            if file.startswith('.'):
                continue
                
            full_path = os.path.join(root, file)
            
            # This is the key: get the path *relative* to the working directory
            relative_path = os.path.relpath(full_path, abs_working_dir)
            
            # Standardize on forward slashes for the AI
            relative_path = relative_path.replace(os.path.sep, '/')
            
            try:
                file_size = os.path.getsize(full_path)
                file_info_list.append(
                    f"- {relative_path}: file_size={file_size} bytes"
                )
            except OSError:
                # Ignore files that might be broken links or unreadable
                continue

    if not file_info_list:
        return "No files found in the working directory."
        
    return "\n".join(file_info_list)


# Update the schema: This function no longer needs a 'directory' parameter
# because it's simpler and more effective to always give the agent the *full* file tree.
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists all files recursively in the project's working directory along with their sizes.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={}, # No parameters needed
    ),
)