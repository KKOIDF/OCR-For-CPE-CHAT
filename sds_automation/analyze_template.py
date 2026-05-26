"""
Analyze DOCX Template Structure
Reads the SDS form template and extracts all fields/paragraphs
"""
import os
from docx import Document

def analyze_template():
    """Analyze template structure"""
    
    template_path = os.path.join(
        os.path.dirname(__file__),
        "..",
        "SDS Form Blank .docx"
    )
    
    if not os.path.exists(template_path):
        print(f"⚠️  Template not found: {template_path}")
        return
    
    print("="*80)
    print("📋 ANALYZING FORM TEMPLATE")
    print("="*80)
    print()
    
    doc = Document(template_path)
    
    print(f"📄 File: SDS Form Blank .docx")
    print(f"📊 Paragraphs: {len(doc.paragraphs)}")
    print(f"📊 Tables: {len(doc.tables)}")
    print()
    
    print("="*80)
    print("FORM FIELDS & STRUCTURE")
    print("="*80)
    print()
    
    # Extract paragraphs
    for i, para in enumerate(doc.paragraphs):
        if para.text.strip():
            # Truncate long text
            text = para.text[:100]
            level = para.style.name if para.style else "Normal"
            print(f"{i:3d}. [{level:15s}] {text}")
    
    print()
    print("="*80)
    print("TABLE ANALYSIS")
    print("="*80)
    print()
    
    for t_idx, table in enumerate(doc.tables):
        print(f"\n📊 Table {t_idx + 1}:")
        print(f"   Rows: {len(table.rows)}")
        print(f"   Cols: {len(table.columns)}")
        
        # Show first few rows
        for r_idx, row in enumerate(table.rows[:5]):
            for c_idx, cell in enumerate(row.cells):
                text = cell.text[:30]
                if text.strip():
                    print(f"   [{r_idx},{c_idx}]: {text}")


if __name__ == "__main__":
    analyze_template()
