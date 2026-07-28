"""
Sample Complaint PDF Generator
================================
Generates a realistic pharmaceutical customer complaint PDF document
for demonstrating the document extraction feature.

This creates a formal complaint report from "Zenith Life Sciences"
about foreign matter contamination in a Metformin API batch.

Run this script to generate the PDF:
    python generate_sample_pdf.py
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch, cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import os


def generate_complaint_pdf():
    """Generate a sample pharmaceutical customer complaint PDF."""
    
    output_path = os.path.join(os.path.dirname(__file__), "sample_complaint.pdf")
    doc = SimpleDocTemplate(output_path, pagesize=A4, 
                           rightMargin=2*cm, leftMargin=2*cm,
                           topMargin=2*cm, bottomMargin=2*cm)
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle', parent=styles['Heading1'],
        fontSize=16, alignment=TA_CENTER, spaceAfter=12
    )
    header_style = ParagraphStyle(
        'Header', parent=styles['Heading2'],
        fontSize=12, spaceAfter=8, textColor=colors.HexColor('#333333')
    )
    normal_style = ParagraphStyle(
        'CustomNormal', parent=styles['Normal'],
        fontSize=10, spaceAfter=6
    )
    
    elements = []
    
    # Title
    elements.append(Paragraph("CUSTOMER COMPLAINT REPORT", title_style))
    elements.append(Paragraph("Confidential - Quality Assurance Department", 
                             ParagraphStyle('Sub', parent=styles['Normal'], 
                                          alignment=TA_CENTER, fontSize=9, 
                                          textColor=colors.gray)))
    elements.append(Spacer(1, 0.5*cm))
    elements.append(HRFlowable(width="100%", color=colors.HexColor('#6C63FF'), thickness=2))
    elements.append(Spacer(1, 0.5*cm))
    
    # Complaint Reference
    ref_data = [
        ['Complaint Reference:', 'CC-2026-00154'],
        ['Date Received:', '12 July 2026'],
        ['Received By:', 'QA Department - Zenith Life Sciences'],
        ['Priority:', 'High'],
    ]
    ref_table = Table(ref_data, colWidths=[3.5*cm, 10*cm])
    ref_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(ref_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Customer Information
    elements.append(Paragraph("1. CUSTOMER INFORMATION", header_style))
    customer_data = [
        ['Customer Name:', 'ABC Formulations Ltd.'],
        ['Contact Person:', 'Mr. Rajesh Kumar, QC Manager'],
        ['Contact Email:', 'rajesh.kumar@abcformulations.com'],
        ['Contact Phone:', '+91-22-4567-8900'],
        ['Complaint Source:', 'Email'],
        ['Customer Type:', 'Bulk API Buyer - Formulations Manufacturer'],
    ]
    customer_table = Table(customer_data, colWidths=[4*cm, 10*cm])
    customer_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    elements.append(customer_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Product Details
    elements.append(Paragraph("2. PRODUCT DETAILS", header_style))
    product_data = [
        ['Product Name:', 'Metformin Hydrochloride API'],
        ['Pharmacopoeia Grade:', 'IP/BP'],
        ['Batch/Lot Number:', 'MFH260712A'],
        ['Quantity Supplied:', '100 kg (4 HDPE Drums)'],
        ['Affected Quantity:', '25 kg (1 HDPE Drum)'],
        ['Manufacturing Date:', '25 June 2026'],
        ['Expiry Date:', 'Not Provided on COA'],
        ['Retest Date:', 'June 2028'],
        ['Dispatch Date:', '28 June 2026'],
        ['Invoice Number:', 'INV-2026-ZLS-4521'],
    ]
    product_table = Table(product_data, colWidths=[4*cm, 10*cm])
    product_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    elements.append(product_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Complaint Description
    elements.append(Paragraph("3. COMPLAINT DESCRIPTION", header_style))
    elements.append(Paragraph(
        "During incoming QC inspection of Batch MFH260712A, the customer observed "
        "dark particulate foreign matter (black specks) in one HDPE drum containing "
        "25 kg of Metformin Hydrochloride API. The contamination was visible upon "
        "opening the drum seal. The remaining 3 drums from the same batch appeared "
        "to be within specification upon visual inspection.",
        normal_style
    ))
    elements.append(Spacer(1, 0.3*cm))
    elements.append(Paragraph(
        "The customer has quarantined the affected drum and requests immediate "
        "investigation. They have also requested a replacement drum and a revised "
        "Certificate of Analysis (COA) for the remaining material.",
        normal_style
    ))
    elements.append(Spacer(1, 0.5*cm))
    
    # Preliminary Assessment
    elements.append(Paragraph("4. PRELIMINARY ASSESSMENT", header_style))
    assessment_data = [
        ['Complaint Category:', 'Foreign Matter Contamination'],
        ['Originating Site Block:', 'Manufacturing - API Synthesis Block B'],
        ['Impacted NPM:', 'HDPE Drum - Primary Packaging'],
        ['Potential Root Cause:', 'Possible contamination during drying/milling stage or packaging seal breach'],
        ['Severity Classification:', 'Major'],
    ]
    assessment_table = Table(assessment_data, colWidths=[4.5*cm, 9.5*cm])
    assessment_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    elements.append(assessment_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Actions Required
    elements.append(Paragraph("5. RECOMMENDED ACTIONS", header_style))
    elements.append(Paragraph("• Initiate formal investigation under CAPA reference", normal_style))
    elements.append(Paragraph("• Retain sample collection from affected drum", normal_style))
    elements.append(Paragraph("• Review batch manufacturing record for Block B operations", normal_style))
    elements.append(Paragraph("• Inspect HDPE drum supply chain integrity", normal_style))
    elements.append(Paragraph("• Issue replacement material from qualified stock", normal_style))
    elements.append(Paragraph("• Notify customer within 48 hours with preliminary findings", normal_style))
    
    elements.append(Spacer(1, 1*cm))
    elements.append(HRFlowable(width="100%", color=colors.gray, thickness=0.5))
    elements.append(Spacer(1, 0.3*cm))
    elements.append(Paragraph(
        "Report prepared by: QA Team, Zenith Life Sciences Pvt. Ltd.",
        ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.gray)
    ))
    
    # Build PDF
    doc.build(elements)
    print(f"Sample complaint PDF generated: {output_path}")
    return output_path


if __name__ == "__main__":
    generate_complaint_pdf()
