import streamlit as st
import fitz  # PyMuPDF
import pdfplumber
from io import BytesIO
import re
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from openai import OpenAI
import json
import os


def extract_sections_with_ai(pdf_bytes, use_ai=False, api_key=None):
    """Extract all sections/points from the PDF with optional AI enhancement"""
    sections = []
    seen_texts = set()
    
    try:
        # Use PyMuPDF for precise text extraction with positions
        doc = fitz.open(stream=BytesIO(pdf_bytes), filetype="pdf")
        
        # Extract all text first for AI analysis
        all_text = ""
        for page_num in range(len(doc)):
            all_text += doc[page_num].get_text() + "\n"
        
        # AI Enhancement (optional)
        ai_sections = []
        if use_ai:
            # Get API key from parameter or environment
            if not api_key:
                api_key = os.environ.get("OPENAI_API_KEY")
            
            if api_key:
                try:
                    # Test connection first
                    with st.spinner("🔍 Testing connection to OpenAI..."):
                        connection_ok, connection_error = test_openai_connection(api_key)
                        if not connection_ok:
                            st.sidebar.warning(f"⚠️ AI connection failed: {connection_error[:50]}...")
                            st.sidebar.info("ℹ️ Continuing with standard detection...")
                            use_ai = False
                    
                    if use_ai:
                        with st.spinner("🤖 AI is analyzing the PDF..."):
                            ai_sections = identify_sections_with_ai(all_text, api_key)
                        
                        if ai_sections:
                            st.sidebar.success(f"🤖 AI identified {len(ai_sections)} sections")
                        else:
                            st.sidebar.warning("⚠️ AI did not find sections. Using standard detection...")
                            use_ai = False
                except Exception as e:
                    error_msg = str(e)
                    st.sidebar.warning(f"⚠️ AI analysis failed: {error_msg[:50]}...")
                    st.sidebar.info("ℹ️ Continuing with standard detection...")
                    use_ai = False
        
        # Standard detection (always runs)
        for page_num in range(len(doc)):
            page = doc[page_num]
            text_dict = page.get_text("dict")
            
            # Extract text blocks that look like sections
            for block in text_dict.get("blocks", []):
                if "lines" in block:
                    for line in block["lines"]:
                        line_text = ""
                        line_bbox = None
                        
                        for span in line["spans"]:
                            line_text += span["text"]
                            if line_bbox is None:
                                line_bbox = list(span["bbox"])
                            else:
                                line_bbox[0] = min(line_bbox[0], span["bbox"][0])
                                line_bbox[1] = min(line_bbox[1], span["bbox"][1])
                                line_bbox[2] = max(line_bbox[2], span["bbox"][2])
                                line_bbox[3] = max(line_bbox[3], span["bbox"][3])
                        
                        line_text = line_text.strip()
                        
                        # Skip empty lines
                        if not line_text or len(line_text) < 3:
                            continue
                        
                        # Detect section patterns (Standard detection)
                        is_section = False
                        
                        # Pattern 1: Bilingual format with "/"
                        if '/' in line_text and len(line_text.split('/')) == 2:
                            parts = line_text.split('/')
                            # Check if both parts have content
                            if len(parts[0].strip()) > 2 and len(parts[1].strip()) > 2:
                                is_section = True
                        
                        # Pattern 2: Common section keywords - but only if line looks like a header
                        line_lower = line_text.lower()
                        section_keywords = [
                            'item', 'observations', 'structural integrity', 'poles', 'bolts',
                            'electrical', 'wiring', 'connections', 'lighting', 'led', 'panels',
                            'surface', 'paint', 'coating', 'banner', 'ad material',
                            'cleanliness', 'surrounding', 'area', 'corrective', 'actions',
                            'inspection', 'initial', 'verification'
                        ]
                        
                        # Only match if:
                        # 1. Contains keyword AND has "/" (bilingual format) OR
                        # 2. Starts with keyword (section header pattern)
                        if any(keyword in line_lower for keyword in section_keywords):
                            # Must be short (section header) AND have "/" separator OR start with keyword
                            if len(line_text) < 120 and ('/' in line_text or 
                                                          line_text.startswith(('Item', 'Observations', 'Structural', 
                                                                              'Poles', 'Electrical', 'Lighting', 
                                                                              'Surface', 'Banner', 'Cleanliness', 'Corrective'))):
                                is_section = True
                        
                        # Pattern 3: Lines that start with common patterns
                        if line_text.startswith(('Item', 'Observations', 'Structural', 'Poles', 
                                                'Electrical', 'Lighting', 'Surface', 'Banner',
                                                'Cleanliness', 'Corrective')):
                            is_section = True
                        
                        # If AI is enabled, also check AI sections
                        ai_confirmed = False
                        if ai_sections:
                            normalized_text = ' '.join(line_text.split())
                            for ai_section in ai_sections:
                                if texts_similar(normalized_text, ai_section):
                                    ai_confirmed = True
                                    is_section = True
                                    break
                        
                        if is_section:
                            # Normalize text for comparison (remove extra spaces)
                            normalized_text = ' '.join(line_text.split())
                            
                            # Avoid duplicates
                            if normalized_text not in seen_texts:
                                seen_texts.add(normalized_text)
                                sections.append({
                                    'text': normalized_text,
                                    'page': page_num,
                                    'bbox': line_bbox,
                                    'y_position': line_bbox[1] if line_bbox else 0,
                                    'ai_confirmed': ai_confirmed
                                })
        
        # Sort sections by page and Y position (top to bottom)
        sections.sort(key=lambda x: (x['page'], x['y_position']))
        
        doc.close()
        
    except Exception as e:
        st.error(f"Error extracting sections: {str(e)}")
        import traceback
        st.error(traceback.format_exc())
    
    return sections


def test_openai_connection(api_key):
    """Test if OpenAI API is accessible"""
    try:
        client = OpenAI(api_key=api_key, timeout=30.0)
        # Simple test call
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "test"}],
            max_tokens=5
        )
        return True, None
    except Exception as e:
        return False, str(e)


def identify_sections_with_ai(text, api_key):
    """Use OpenAI to identify sections in the PDF text with retry mechanism"""
    import time
    
    # First, test connection
    connection_ok, connection_error = test_openai_connection(api_key)
    if not connection_ok:
        raise ConnectionError(f"OpenAI API is not accessible: {connection_error}")
    
    prompt = f"""Analyze this PDF text and identify all section headers/titles. 
A section header is typically:
- A line with bilingual format (English / Arabic)
- A line that starts with keywords like "Item", "Observations", "Structural", etc.
- A short line (less than 100 characters) that appears to be a category or section title

Return ONLY a JSON array of section texts, nothing else. Example format:
["Item / البند", "Observations / الملاحظات", "Structural Integrity / سلامة الهيكل المعدني"]

PDF Text:
{text[:4000]}
"""
    
    # Retry mechanism for connection issues
    max_retries = 3
    retry_delay = 2  # seconds
    
    for attempt in range(max_retries):
        try:
            client = OpenAI(
                api_key=api_key,
                timeout=60.0,  # 60 second timeout
                max_retries=0  # We handle retries manually
            )
            
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a PDF document analyzer. Extract section headers and return them as a JSON array."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            result = response.choices[0].message.content.strip()
            
            # Try to extract JSON array
            if result.startswith('['):
                sections = json.loads(result)
                return sections
            else:
                # Try to find JSON in the response
                import re
                json_match = re.search(r'\[.*\]', result, re.DOTALL)
                if json_match:
                    sections = json.loads(json_match.group())
                    return sections
            
            return []
            
        except Exception as e:
            error_msg = str(e).lower()
            error_type = type(e).__name__
            
            # If it's a connection error and we have retries left, retry
            if attempt < max_retries - 1:
                if "connection" in error_msg or "timeout" in error_msg or "connect" in error_msg or error_type == "ConnectionError":
                    time.sleep(retry_delay * (attempt + 1))  # Exponential backoff
                    continue
            
            # If all retries failed or it's a different error, raise it
            raise e


def texts_similar(text1, text2, threshold=0.7):
    """Check if two texts are similar (for AI matching)"""
    text1_lower = text1.lower().strip()
    text2_lower = text2.lower().strip()
    
    # Exact match
    if text1_lower == text2_lower:
        return True
    
    # One contains the other
    if text1_lower in text2_lower or text2_lower in text1_lower:
        return True
    
    # Word overlap
    words1 = set(text1_lower.split())
    words2 = set(text2_lower.split())
    if words1 and words2:
        overlap = len(words1 & words2) / max(len(words1), len(words2))
        return overlap >= threshold
    
    return False


def remove_sections_from_pdf(pdf_bytes, sections, indices_to_remove):
    """Remove selected sections from PDF using precise redaction - simple and reliable"""
    try:
        doc = fitz.open(stream=BytesIO(pdf_bytes), filetype="pdf")
        
        # Get sections to remove
        sections_to_remove = [sections[i] for i in indices_to_remove]
        sections_to_remove_texts = {s['text'].lower().strip() for s in sections_to_remove}
        
        # Process each page
        for page_num in range(len(doc)):
            page = doc[page_num]
            rects_to_redact = []
            
            # Get all text blocks on the page
            text_dict = page.get_text("dict")
            
            # Find sections to remove by matching text
            for block in text_dict.get("blocks", []):
                if "lines" in block:
                    for line in block["lines"]:
                        line_text = ""
                        line_bbox = None
                        
                        for span in line["spans"]:
                            line_text += span["text"]
                            if line_bbox is None:
                                line_bbox = list(span["bbox"])
                            else:
                                line_bbox[0] = min(line_bbox[0], span["bbox"][0])
                                line_bbox[1] = min(line_bbox[1], span["bbox"][1])
                                line_bbox[2] = max(line_bbox[2], span["bbox"][2])
                                line_bbox[3] = max(line_bbox[3], span["bbox"][3])
                        
                        line_text_normalized = line_text.lower().strip()
                        
                        # Check if this line matches any section to remove - VERY STRICT MATCHING
                        should_remove = False
                        for section in sections_to_remove:
                            if section['page'] != page_num:
                                continue
                                
                            section_text_normalized = section['text'].lower().strip()
                            
                            # Method 1: Bbox matching - MOST RELIABLE (check Y position match)
                            if 'bbox' in section and section['bbox'] and line_bbox:
                                section_bbox = section['bbox']
                                # Check if Y positions match exactly (same line) - very strict tolerance
                                y_diff = abs(line_bbox[1] - section_bbox[1])
                                if y_diff < 3:  # Very strict - only same line
                                    should_remove = True
                                    break
                            
                            # Method 2: Exact text match (fallback if bbox not available)
                            if line_text_normalized == section_text_normalized:
                                should_remove = True
                                break
                            
                            # Method 3: Very close text match - only if texts are almost identical
                            # Check if 90% of characters match (for minor formatting differences)
                            if len(line_text_normalized) > 5 and len(section_text_normalized) > 5:
                                # Remove spaces and special chars for comparison
                                line_clean = ''.join(c for c in line_text_normalized if c.isalnum())
                                section_clean = ''.join(c for c in section_text_normalized if c.isalnum())
                                
                                if line_clean == section_clean:
                                    should_remove = True
                                    break
                        
                        if should_remove and line_bbox:
                            # Add padding for complete removal
                            padding = 2
                            rect = fitz.Rect(
                                line_bbox[0] - padding,
                                line_bbox[1] - padding,
                                line_bbox[2] + padding,
                                line_bbox[3] + padding
                            )
                            rects_to_redact.append(rect)
            
            # Apply redactions
            for rect in rects_to_redact:
                page.add_redact_annot(rect, fill=(1, 1, 1))
            
            if rects_to_redact:
                page.apply_redactions()
        
        # Save to bytes
        output_bytes = BytesIO()
        doc.save(output_bytes)
        doc.close()
        output_bytes.seek(0)
        
        return output_bytes.getvalue()
    
    except Exception as e:
        st.error(f"Error modifying PDF: {str(e)}")
        import traceback
        st.error(traceback.format_exc())
        return None


# Streamlit UI
st.set_page_config(page_title="PDF Section Remover", page_icon="📄", layout="wide")

st.title("📄 PDF Section Remover")
st.markdown("**Automatically detect and remove sections from your PDF files**")
st.markdown("---")

# OpenAI API Configuration - OPTIONAL
st.sidebar.markdown("### 🤖 AI Configuration (Optional)")
st.sidebar.info("💡 AI enhancement is optional. Standard detection is enabled by default.")

use_ai = st.sidebar.checkbox("Use AI Enhancement", value=False, help="Enable AI for better section detection")
api_key = None

if use_ai:
    api_key = st.sidebar.text_input("OpenAI API Key", type="password", help="Enter your OpenAI API key")
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key
        st.sidebar.success("✅ API Key configured")
    else:
        st.sidebar.warning("⚠️ Please enter your API key to use AI")
        use_ai = False

# File upload
uploaded_file = st.file_uploader(
    "📤 Choose a PDF file", 
    type="pdf",
    help="Upload a PDF file with sections/points you want to modify"
)

if uploaded_file is not None:
    # Read PDF
    pdf_bytes = uploaded_file.read()
    
    # Store in session state
    if 'pdf_bytes' not in st.session_state:
        st.session_state.pdf_bytes = pdf_bytes
    
    # Show preview of original PDF
    st.subheader("📄 Preview of Original PDF")
    try:
        st.pdf(pdf_bytes)
    except:
        st.warning("PDF preview not available. You can still proceed with the analysis.")
    st.markdown("---")
    
    # Parse PDF to extract sections
    with st.spinner("Analyzing PDF structure..." + (" 🤖 Using AI..." if use_ai else "")):
        sections = extract_sections_with_ai(pdf_bytes, use_ai=use_ai, api_key=api_key)
    
    if sections:
        st.success(f"Found {len(sections)} sections/points in the PDF!")
        
        # Display sections with checkboxes
        st.subheader("Select sections to remove:")
        
        # Create checkboxes for each section
        selected_to_remove = []
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("**📋 Detected Sections/Points:**")
            st.markdown("---")
            
            # Use expander for better organization
            with st.expander(f"View all {len(sections)} sections", expanded=True):
                for i, section in enumerate(sections):
                    section_text = section['text']
                    # Truncate for display
                    display_text = section_text[:100] + "..." if len(section_text) > 100 else section_text
                    
                    if st.checkbox(f"**{i+1}.** {display_text}", key=f"section_{i}"):
                        selected_to_remove.append(i)
        
        with col2:
            st.markdown("**📊 Summary:**")
            st.markdown("---")
            st.metric("Total Sections", len(sections))
            st.metric("Selected to Remove", len(selected_to_remove))
            
            if selected_to_remove:
                st.markdown("**Selected sections:**")
                for idx in selected_to_remove:
                    section_text = sections[idx]['text'][:50] + "..." if len(sections[idx]['text']) > 50 else sections[idx]['text']
                    st.write(f"• {section_text}")
            else:
                st.info("👈 Select sections from the list to remove them.")
        
        # Generate modified PDF
        if st.button("🚀 Generate Modified PDF", type="primary"):
            if selected_to_remove:
                with st.spinner("Generating modified PDF..."):
                    modified_pdf_bytes = remove_sections_from_pdf(pdf_bytes, sections, selected_to_remove)
                    
                    if modified_pdf_bytes:
                        st.success("✅ PDF generated successfully!")
                        
                        # Show preview of modified PDF
                        st.subheader("📄 Preview of Modified PDF")
                        try:
                            st.pdf(modified_pdf_bytes)
                        except:
                            st.info("PDF preview not available. Please download to view.")
                        st.markdown("---")
                        
                        # Download button
                        st.download_button(
                            label="📥 Download Modified PDF",
                            data=modified_pdf_bytes,
                            file_name=f"modified_{uploaded_file.name}",
                            mime="application/pdf"
                        )
                        
                        st.info("💡 Review the preview above, then click the download button to save your modified PDF.")
            else:
                st.warning("Please select at least one section to remove.")
    else:
        st.warning("No sections detected. The PDF might not have the expected format.")
