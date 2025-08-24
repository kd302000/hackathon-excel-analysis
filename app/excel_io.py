from typing import List, Tuple, Dict, Any, Optional
import pandas as pd
import logging
import os
import mimetypes

# Column name constants
AREA_COL = 'Area of Review'
DESC_COL = 'Description'
CLAUSE_COL = 'Clause'
RISK_COL = 'Particulars of the Clause'
ANALYSIS_COL = 'Suggested Revision'
SUGGESTION_COL = 'Reviewed By'

# Expected output columns
OUTPUT_COLUMNS = [
    AREA_COL,
    DESC_COL,
    CLAUSE_COL,
    RISK_COL,
    ANALYSIS_COL,
    SUGGESTION_COL
]

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,  # Set to DEBUG to see all messages
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('app.log', mode='w')
    ]
)
logger = logging.getLogger(__name__)

# Suppress verbose logging from libraries
logging.getLogger('openpyxl').setLevel(logging.WARNING)
logging.getLogger('urllib3').setLevel(logging.WARNING)

def load_rows(path: str) -> Tuple[pd.DataFrame, List[Dict[str, Any]]]:
    """Load rows from an Excel file with flexible column handling.
    
    Args:
        path: Path to the Excel file
        
    Returns:
        Tuple containing:
        - DataFrame: The loaded Excel data
        - List[Dict]: List of tasks with row_index, area_of_review, and description
    """
    try:
        # Verify file exists and is not empty
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {path}")
            
        file_size = os.path.getsize(path)
        logger.info(f"Processing file: {path}, size: {file_size} bytes")
        
        if file_size == 0:
            raise ValueError("Uploaded file is empty")
        
        # Try to detect file type by content
        with open(path, 'rb') as f:
            header = f.read(8)
            logger.debug(f"File header: {header!r}")
            
            if header.startswith(b'PK\x03\x04'):
                logger.info("Detected .xlsx format by header")
                engine = 'openpyxl'
            elif header.startswith(b'\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1'):
                logger.info("Detected .xls format by header")
                engine = 'xlrd'
            else:
                logger.warning("Could not determine Excel format by header, will try all engines")
                engine = None
        
        # Get file extension for fallback
        _, ext = os.path.splitext(path)
        ext = ext.lower()
        logger.info(f"File extension: {ext}")
        
        # Try to read with detected engine or try all engines
        engines_to_try = []
        if engine:
            engines_to_try = [engine]
        else:
            engines_to_try = ['openpyxl', 'xlrd']
            
        last_error = None
        for current_engine in engines_to_try:
            try:
                logger.info(f"Trying to read with engine: {current_engine}")
                df = pd.read_excel(path, engine=current_engine)
                logger.info(f"Successfully read file with {current_engine}")
                break
            except Exception as e:
                last_error = e
                logger.warning(f"Failed to read with {current_engine}: {str(e)}")
        else:
            # If we get here, all engines failed
            if last_error:
                logger.error(f"All engines failed to read the file. Last error: {str(last_error)}")
            raise ValueError(
                "Unable to read the Excel file. It may be corrupted, password protected, "
                "or in an unsupported format. Please ensure it's a valid Excel file "
                "(.xlsx, .xls) that can be opened in Microsoft Excel."
            )
        
        
        if df.empty:
            logger.warning("Excel file is empty")
            return df, []
            
        logger.info(f"Loaded Excel with columns: {list(df.columns)}")
        
        # Clean column names and find potential columns of interest
        df.columns = [str(col).strip() for col in df.columns]
        
        # Try to identify the main content columns
        area_col = None
        desc_col = None
        
        # Look for common column names that might contain the area/review information
        possible_area_columns = [
            'area of review', 'agreement name', 'section', 'title', 'topic',
            'category', 'subject', 'item', 'description', 'details'
        ]
        
        # Find the first column that matches any of the possible names
        for col in df.columns:
            col_lower = str(col).lower()
            if not area_col and any(area in col_lower for area in possible_area_columns):
                area_col = col
                logger.info(f"Identified area column: {area_col}")
            # If we've found the area column, look for a description column
            elif area_col and not desc_col and col != area_col:
                desc_col = col
                logger.info(f"Using description column: {desc_col}")
        
        # If no columns matched our patterns, use first two columns
        if not area_col and len(df.columns) > 0:
            area_col = df.columns[0]
            logger.info(f"Using first column as area: {area_col}")
            if len(df.columns) > 1:
                desc_col = df.columns[1]
                logger.info(f"Using second column as description: {desc_col}")
        
        # Build tasks
        tasks = []
        for idx, row in df.iterrows():
            try:
                area = str(row.get(area_col, "")).strip()
                if not area or area.lower() == 'nan':
                    continue
                    
                desc = str(row.get(desc_col, "")).strip() if desc_col else ""
                
                tasks.append({
                    "row_index": int(idx),
                    "area_of_review": area,
                    "description": desc
                })
                
            except Exception as e:
                logger.warning(f"Error processing row {idx}: {str(e)}")
                continue
                
        logger.info(f"Successfully processed {len(tasks)} tasks from Excel")
        return df, tasks
        
    except Exception as e:
        logger.error(f"Error loading Excel file: {str(e)}")
        raise

def write_results(df: pd.DataFrame, results: List[Dict[str, Any]]) -> pd.DataFrame:
    """Write LLM results back to the DataFrame.
    
    Args:
        df: Original DataFrame
        results: List of result dictionaries from ask_llm
        
    Returns:
        DataFrame with results added
    """
    try:
        logger.info(f"Starting to write {len(results)} results to DataFrame")
        
        # Ensure all required columns exist in the DataFrame
        for col in [CLAUSE_COL, RISK_COL, ANALYSIS_COL, SUGGESTION_COL]:
            if col not in df.columns:
                logger.debug(f"Adding missing column: {col}")
                df[col] = ""
        
        # Update DataFrame with results
        for i, result in enumerate(results):
            try:
                idx = result.get('row_index')
                if idx is not None and 0 <= idx < len(df):
                    logger.debug(f"Processing result {i+1}/{len(results)} for row {idx}")
                    
                    # Map LLM response fields to Excel columns
                    df.at[idx, CLAUSE_COL] = result.get('clause_numbers', 'N/A')
                    df.at[idx, RISK_COL] = result.get('particulars', 'N/A')
                    df.at[idx, ANALYSIS_COL] = result.get('suggested_revision', 'N/A')
                    
                    # Add hits information to the suggestion column
                    hits = result.get('hits', [])
                    if hits:
                        hit_texts = [f"Page {h.get('page', 'N/A')}: {h.get('text', '')[:200]}..." for h in hits[:3]]
                        df.at[idx, SUGGESTION_COL] = "\n\n".join(hit_texts)
                    
                else:
                    logger.warning(f"Invalid row index {idx} in result {i+1}")
            except Exception as e:
                logger.error(f"Error processing result {i+1}: {str(e)}")
                logger.error(f"Result data: {result}")
        
        logger.info("Successfully wrote all results to DataFrame")
        return df
    except Exception as e:
        logger.error(f"Error writing results to DataFrame: {str(e)}")
        raise
        raise
