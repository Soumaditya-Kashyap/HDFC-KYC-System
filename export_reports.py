"""
Export Reports Module for HDFC Bank Digital KYC System
Generates PDF and Excel reports for KYC applications
"""

import io
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from openpyxl import Workbook
from openpyxl.styles import Font, Fill, PatternFill, Border, Side, Alignment
from openpyxl.utils import get_column_letter


# HDFC Brand Colors
HDFC_BLUE = colors.HexColor('#004c8f')
HDFC_RED = colors.HexColor('#ed1c24')
HDFC_LIGHT_BLUE = colors.HexColor('#e8f4fc')


def generate_applications_pdf(applications, stats, title="KYC Applications Report"):
    """
    Generate a PDF report of KYC applications
    
    Args:
        applications: List of application dictionaries
        stats: Statistics dictionary
        title: Report title
    
    Returns:
        BytesIO buffer containing the PDF
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, 
                           rightMargin=0.5*inch, leftMargin=0.5*inch,
                           topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=HDFC_BLUE,
        alignment=TA_CENTER,
        spaceAfter=20
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.grey,
        alignment=TA_CENTER,
        spaceAfter=30
    )
    
    section_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=HDFC_BLUE,
        spaceBefore=20,
        spaceAfter=10
    )
    
    # Header
    elements.append(Paragraph("🏦 HDFC Bank", title_style))
    elements.append(Paragraph(title, ParagraphStyle(
        'ReportTitle',
        parent=styles['Heading2'],
        fontSize=16,
        alignment=TA_CENTER,
        spaceAfter=5
    )))
    elements.append(Paragraph(
        f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
        subtitle_style
    ))
    
    # Summary Statistics
    elements.append(Paragraph("📊 Summary Statistics", section_style))
    
    stats_data = [
        ['Total Applications', 'Approved', 'Pending', 'Rejected', 'In Progress'],
        [
            str(stats.get('total', 0)),
            str(stats.get('approved', 0)),
            str(stats.get('pending', 0)),
            str(stats.get('rejected', 0)),
            str(stats.get('in_progress', 0))
        ]
    ]
    
    stats_table = Table(stats_data, colWidths=[1.5*inch]*5)
    stats_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HDFC_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('TOPPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, 1), HDFC_LIGHT_BLUE),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, 1), 14),
        ('BOTTOMPADDING', (0, 1), (-1, 1), 10),
        ('TOPPADDING', (0, 1), (-1, 1), 10),
        ('GRID', (0, 0), (-1, -1), 1, HDFC_BLUE),
    ]))
    elements.append(stats_table)
    elements.append(Spacer(1, 20))
    
    # Applications Table
    elements.append(Paragraph("📋 Application Details", section_style))
    
    if applications:
        # Table header
        table_data = [['#', 'Application ID', 'Name', 'Email', 'Status', 'Date']]
        
        # Add application rows
        for i, app in enumerate(applications[:100], 1):  # Limit to 100 for PDF
            app_id = str(app.get('application_number', 'N/A'))[:15] + '...' if len(str(app.get('application_number', ''))) > 15 else str(app.get('application_number', 'N/A'))
            name = str(app.get('full_name', 'N/A'))[:20]
            email = str(app.get('email', 'N/A'))[:25]
            status = str(app.get('status', 'N/A')).replace('_', ' ').title()
            date = str(app.get('created_at', 'N/A'))[:10] if app.get('created_at') else 'N/A'
            
            table_data.append([str(i), app_id, name, email, status, date])
        
        # Create table with proper column widths
        app_table = Table(table_data, colWidths=[0.4*inch, 1.3*inch, 1.4*inch, 2*inch, 1*inch, 0.9*inch])
        
        # Style the table
        table_style = TableStyle([
            # Header styling
            ('BACKGROUND', (0, 0), (-1, 0), HDFC_BLUE),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('TOPPADDING', (0, 0), (-1, 0), 10),
            
            # Body styling
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('ALIGN', (0, 0), (0, -1), 'CENTER'),
            ('ALIGN', (4, 0), (4, -1), 'CENTER'),
            ('ALIGN', (5, 0), (5, -1), 'CENTER'),
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('LINEBELOW', (0, 0), (-1, 0), 2, HDFC_BLUE),
        ])
        
        # Alternate row colors
        for i in range(1, len(table_data)):
            if i % 2 == 0:
                table_style.add('BACKGROUND', (0, i), (-1, i), HDFC_LIGHT_BLUE)
        
        # Color-code status
        for i, row in enumerate(table_data[1:], 1):
            status = row[4].lower()
            if 'approved' in status:
                table_style.add('TEXTCOLOR', (4, i), (4, i), colors.HexColor('#28a745'))
            elif 'rejected' in status:
                table_style.add('TEXTCOLOR', (4, i), (4, i), colors.HexColor('#dc3545'))
            elif 'pending' in status or 'submitted' in status:
                table_style.add('TEXTCOLOR', (4, i), (4, i), colors.HexColor('#fd7e14'))
        
        app_table.setStyle(table_style)
        elements.append(app_table)
        
        if len(applications) > 100:
            elements.append(Spacer(1, 10))
            elements.append(Paragraph(
                f"Note: Showing first 100 of {len(applications)} applications. Export to Excel for complete data.",
                ParagraphStyle('Note', parent=styles['Normal'], fontSize=9, textColor=colors.grey, alignment=TA_CENTER)
            ))
    else:
        elements.append(Paragraph(
            "No applications found.",
            ParagraphStyle('NoData', parent=styles['Normal'], alignment=TA_CENTER, textColor=colors.grey)
        ))
    
    # Footer
    elements.append(Spacer(1, 30))
    elements.append(Paragraph(
        "© HDFC Bank Digital KYC System - Confidential Report",
        ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey, alignment=TA_CENTER)
    ))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer


def generate_applications_excel(applications, stats, title="KYC Applications"):
    """
    Generate an Excel report of KYC applications
    
    Args:
        applications: List of application dictionaries
        stats: Statistics dictionary
        title: Report title
    
    Returns:
        BytesIO buffer containing the Excel file
    """
    buffer = io.BytesIO()
    wb = Workbook()
    
    # Styles
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(start_color="004c8f", end_color="004c8f", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    
    cell_alignment = Alignment(horizontal="left", vertical="center")
    center_alignment = Alignment(horizontal="center", vertical="center")
    
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Summary Sheet
    ws_summary = wb.active
    ws_summary.title = "Summary"
    
    # Title
    ws_summary.merge_cells('A1:E1')
    ws_summary['A1'] = f"🏦 HDFC Bank - {title}"
    ws_summary['A1'].font = Font(bold=True, size=16, color="004c8f")
    ws_summary['A1'].alignment = Alignment(horizontal="center")
    
    ws_summary.merge_cells('A2:E2')
    ws_summary['A2'] = f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
    ws_summary['A2'].font = Font(size=10, color="666666")
    ws_summary['A2'].alignment = Alignment(horizontal="center")
    
    # Stats headers
    stats_headers = ['Metric', 'Count']
    for col, header in enumerate(stats_headers, 1):
        cell = ws_summary.cell(row=4, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    # Stats data
    stats_rows = [
        ('Total Applications', stats.get('total', 0)),
        ('Approved', stats.get('approved', 0)),
        ('Pending Review', stats.get('pending', 0)),
        ('Rejected', stats.get('rejected', 0)),
        ('In Progress', stats.get('in_progress', 0)),
        ('Approval Rate (%)', f"{stats.get('approval_rate', 0):.1f}%"),
    ]
    
    for row_idx, (metric, value) in enumerate(stats_rows, 5):
        ws_summary.cell(row=row_idx, column=1, value=metric).border = thin_border
        ws_summary.cell(row=row_idx, column=2, value=value).border = thin_border
        ws_summary.cell(row=row_idx, column=2).alignment = center_alignment
    
    # Set column widths
    ws_summary.column_dimensions['A'].width = 25
    ws_summary.column_dimensions['B'].width = 15
    
    # Applications Sheet
    ws_apps = wb.create_sheet("Applications")
    
    # Headers
    headers = [
        'Sr. No.', 'Application ID', 'Full Name', 'Email', 'Phone', 
        'Status', 'Aadhaar Number', 'PAN Number', 'Created Date', 'Updated Date'
    ]
    
    for col, header in enumerate(headers, 1):
        cell = ws_apps.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border
    
    # Data rows
    status_colors = {
        'approved': PatternFill(start_color="d4edda", end_color="d4edda", fill_type="solid"),
        'rejected': PatternFill(start_color="f8d7da", end_color="f8d7da", fill_type="solid"),
        'submitted': PatternFill(start_color="fff3cd", end_color="fff3cd", fill_type="solid"),
        'pending_review': PatternFill(start_color="fff3cd", end_color="fff3cd", fill_type="solid"),
        'in_progress': PatternFill(start_color="cce5ff", end_color="cce5ff", fill_type="solid"),
        'video_kyc_required': PatternFill(start_color="e2d5f1", end_color="e2d5f1", fill_type="solid"),
    }
    
    for row_idx, app in enumerate(applications, 2):
        status = str(app.get('status', '')).lower()
        row_fill = status_colors.get(status, None)
        
        cells_data = [
            (row_idx - 1, center_alignment),
            (app.get('application_number', 'N/A'), cell_alignment),
            (app.get('full_name', 'N/A'), cell_alignment),
            (app.get('email', 'N/A'), cell_alignment),
            (app.get('phone', 'N/A'), center_alignment),
            (str(app.get('status', 'N/A')).replace('_', ' ').title(), center_alignment),
            (app.get('aadhaar_number', 'N/A'), center_alignment),
            (app.get('pan_number', 'N/A'), center_alignment),
            (str(app.get('created_at', 'N/A'))[:19] if app.get('created_at') else 'N/A', center_alignment),
            (str(app.get('updated_at', 'N/A'))[:19] if app.get('updated_at') else 'N/A', center_alignment),
        ]
        
        for col, (value, alignment) in enumerate(cells_data, 1):
            cell = ws_apps.cell(row=row_idx, column=col, value=value)
            cell.alignment = alignment
            cell.border = thin_border
            if row_fill:
                cell.fill = row_fill
    
    # Set column widths
    col_widths = [8, 25, 20, 30, 15, 15, 20, 15, 20, 20]
    for i, width in enumerate(col_widths, 1):
        ws_apps.column_dimensions[get_column_letter(i)].width = width
    
    # Freeze header row
    ws_apps.freeze_panes = 'A2'
    
    wb.save(buffer)
    buffer.seek(0)
    return buffer


def generate_single_application_pdf(application, documents, verifications, face_verification):
    """
    Generate a detailed PDF report for a single KYC application
    
    Args:
        application: Application dictionary
        documents: List of document dictionaries
        verifications: List of verification log dictionaries
        face_verification: Face verification result dictionary
    
    Returns:
        BytesIO buffer containing the PDF
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                           rightMargin=0.5*inch, leftMargin=0.5*inch,
                           topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=HDFC_BLUE,
        alignment=TA_CENTER,
        spaceAfter=5
    )
    
    section_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=HDFC_BLUE,
        spaceBefore=15,
        spaceAfter=8,
        borderPadding=5
    )
    
    # Header
    elements.append(Paragraph("🏦 HDFC Bank", title_style))
    elements.append(Paragraph("Digital KYC Application Report", ParagraphStyle(
        'Subtitle',
        parent=styles['Heading3'],
        fontSize=14,
        alignment=TA_CENTER,
        spaceAfter=20
    )))
    
    # Application Status Banner
    status = str(application.get('status', 'Unknown')).replace('_', ' ').title()
    status_color = colors.HexColor('#28a745') if 'approved' in status.lower() else (
        colors.HexColor('#dc3545') if 'rejected' in status.lower() else colors.HexColor('#fd7e14')
    )
    
    status_table = Table([[f"Status: {status}"]], colWidths=[7*inch])
    status_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, 0), status_color),
        ('TEXTCOLOR', (0, 0), (0, 0), colors.white),
        ('ALIGN', (0, 0), (0, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (0, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (0, 0), 14),
        ('BOTTOMPADDING', (0, 0), (0, 0), 12),
        ('TOPPADDING', (0, 0), (0, 0), 12),
    ]))
    elements.append(status_table)
    elements.append(Spacer(1, 15))
    
    # Application Details
    elements.append(Paragraph("📋 Application Information", section_style))
    
    app_details = [
        ['Application ID:', application.get('application_number', 'N/A')],
        ['Full Name:', application.get('full_name', 'N/A')],
        ['Email:', application.get('email', 'N/A')],
        ['Phone:', application.get('phone', 'N/A')],
        ['Date of Birth:', application.get('date_of_birth', 'N/A')],
        ['Address:', application.get('address', 'N/A')],
        ['Aadhaar Number:', application.get('aadhaar_number', 'N/A')],
        ['PAN Number:', application.get('pan_number', 'N/A')],
        ['Application Date:', str(application.get('created_at', 'N/A'))[:19] if application.get('created_at') else 'N/A'],
        ['Last Updated:', str(application.get('updated_at', 'N/A'))[:19] if application.get('updated_at') else 'N/A'],
    ]
    
    app_table = Table(app_details, colWidths=[1.8*inch, 5.2*inch])
    app_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 0), (0, -1), HDFC_LIGHT_BLUE),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(app_table)
    
    # Documents Section
    elements.append(Paragraph("📄 Uploaded Documents", section_style))
    
    if documents:
        doc_data = [['Document Type', 'File', 'Uploaded']]
        for doc in documents:
            doc_type = str(doc.get('document_type', 'N/A')).replace('_', ' ').title()
            file_path = str(doc.get('file_path', 'N/A')).split('/')[-1][:30]
            uploaded = str(doc.get('uploaded_at', 'N/A'))[:19] if doc.get('uploaded_at') else 'N/A'
            doc_data.append([doc_type, file_path, uploaded])
        
        doc_table = Table(doc_data, colWidths=[2*inch, 3*inch, 2*inch])
        doc_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HDFC_BLUE),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ]))
        elements.append(doc_table)
    else:
        elements.append(Paragraph("No documents uploaded.", 
            ParagraphStyle('NoData', parent=styles['Normal'], textColor=colors.grey)))
    
    # Face Verification Section
    elements.append(Paragraph("👤 Face Verification", section_style))
    
    if face_verification:
        match_status = "✅ MATCH" if face_verification.get('is_match') else "❌ NO MATCH"
        confidence = f"{face_verification.get('confidence_score', 0):.1f}%" if face_verification.get('confidence_score') else "N/A"
        
        face_data = [
            ['Match Status', 'Confidence Score', 'Verified At'],
            [match_status, confidence, str(face_verification.get('verified_at', 'N/A'))[:19] if face_verification.get('verified_at') else 'N/A']
        ]
        
        face_table = Table(face_data, colWidths=[2.3*inch, 2.3*inch, 2.4*inch])
        face_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HDFC_BLUE),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ]))
        
        # Color the match status
        if face_verification.get('is_match'):
            face_table.setStyle(TableStyle([('TEXTCOLOR', (0, 1), (0, 1), colors.HexColor('#28a745'))]))
        else:
            face_table.setStyle(TableStyle([('TEXTCOLOR', (0, 1), (0, 1), colors.HexColor('#dc3545'))]))
        
        elements.append(face_table)
    else:
        elements.append(Paragraph("Face verification not performed.", 
            ParagraphStyle('NoData', parent=styles['Normal'], textColor=colors.grey)))
    
    # Verification History
    elements.append(Paragraph("📜 Verification History", section_style))
    
    if verifications:
        ver_data = [['Action', 'Status', 'Details', 'Date']]
        for ver in verifications[:15]:  # Limit to 15 entries
            action = str(ver.get('action', 'N/A')).replace('_', ' ').title()
            status = str(ver.get('status', 'N/A')).title()
            details = str(ver.get('details', 'N/A'))[:40] + '...' if len(str(ver.get('details', ''))) > 40 else str(ver.get('details', 'N/A'))
            date = str(ver.get('created_at', 'N/A'))[:16] if ver.get('created_at') else 'N/A'
            ver_data.append([action, status, details, date])
        
        ver_table = Table(ver_data, colWidths=[1.5*inch, 1*inch, 3*inch, 1.5*inch])
        ver_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HDFC_BLUE),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
            ('ALIGN', (3, 0), (3, -1), 'CENTER'),
        ]))
        elements.append(ver_table)
    else:
        elements.append(Paragraph("No verification history available.", 
            ParagraphStyle('NoData', parent=styles['Normal'], textColor=colors.grey)))
    
    # Footer
    elements.append(Spacer(1, 30))
    elements.append(Paragraph(
        f"© HDFC Bank Digital KYC System - Report generated on {datetime.now().strftime('%B %d, %Y')}",
        ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey, alignment=TA_CENTER)
    ))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer


def generate_analytics_pdf(analytics_data, title="KYC Analytics Report"):
    """
    Generate a PDF report of analytics data
    
    Args:
        analytics_data: Analytics dictionary from get_analytics_data()
        title: Report title
    
    Returns:
        BytesIO buffer containing the PDF
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                           rightMargin=0.5*inch, leftMargin=0.5*inch,
                           topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Styles
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=22,
        textColor=HDFC_BLUE,
        alignment=TA_CENTER,
        spaceAfter=5
    )
    
    section_style = ParagraphStyle(
        'SectionHeader',
        parent=styles['Heading2'],
        fontSize=13,
        textColor=HDFC_BLUE,
        spaceBefore=20,
        spaceAfter=10
    )
    
    # Header
    elements.append(Paragraph("🏦 HDFC Bank", title_style))
    elements.append(Paragraph(title, ParagraphStyle(
        'Subtitle',
        parent=styles['Heading3'],
        fontSize=14,
        alignment=TA_CENTER,
        spaceAfter=5
    )))
    elements.append(Paragraph(
        f"Report Period: Last 7 Days | Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
        ParagraphStyle('DateLine', parent=styles['Normal'], fontSize=10, textColor=colors.grey, alignment=TA_CENTER, spaceAfter=25)
    ))
    
    # Key Metrics
    elements.append(Paragraph("📊 Key Metrics", section_style))
    
    metrics_data = [
        ['Total Applications', 'Approved', 'Pending Review', 'Rejected', 'Approval Rate'],
        [
            str(analytics_data.get('total_applications', 0)),
            str(analytics_data.get('approved', 0)),
            str(analytics_data.get('pending_review', 0)),
            str(analytics_data.get('rejected', 0)),
            f"{analytics_data.get('approval_rate', 0)}%"
        ]
    ]
    
    metrics_table = Table(metrics_data, colWidths=[1.4*inch]*5)
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HDFC_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('TOPPADDING', (0, 0), (-1, -1), 10),
        ('BACKGROUND', (0, 1), (-1, 1), HDFC_LIGHT_BLUE),
        ('FONTNAME', (0, 1), (-1, 1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 1), (-1, 1), 14),
        ('GRID', (0, 0), (-1, -1), 1, HDFC_BLUE),
    ]))
    elements.append(metrics_table)
    
    # Daily Trend
    elements.append(Paragraph("📈 Daily Application Trend (Last 7 Days)", section_style))
    
    daily_data = analytics_data.get('daily_applications', [])
    if daily_data:
        trend_table_data = [['Date', 'Applications']]
        for day in daily_data:
            trend_table_data.append([day.get('date', 'N/A'), str(day.get('count', 0))])
        
        trend_table = Table(trend_table_data, colWidths=[3.5*inch, 3.5*inch])
        trend_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HDFC_BLUE),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        elements.append(trend_table)
    
    # Status Distribution
    elements.append(Paragraph("🥧 Status Distribution", section_style))
    
    status_data = analytics_data.get('status_breakdown', [])
    if status_data:
        status_table_data = [['Status', 'Count', 'Percentage']]
        total = sum(s.get('count', 0) for s in status_data)
        for status in status_data:
            count = status.get('count', 0)
            pct = f"{(count/total*100):.1f}%" if total > 0 else "0%"
            status_name = str(status.get('status', 'Unknown')).replace('_', ' ').title()
            status_table_data.append([status_name, str(count), pct])
        
        status_table = Table(status_table_data, colWidths=[2.5*inch, 2*inch, 2.5*inch])
        status_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HDFC_BLUE),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ]))
        elements.append(status_table)
    
    # Verification Stats
    elements.append(Paragraph("✅ Verification Statistics", section_style))
    
    ver_stats_data = [
        ['Verification Type', 'Verified Count'],
        ['Aadhaar Verification', str(analytics_data.get('aadhaar_verified', 0))],
        ['PAN Card Verification', str(analytics_data.get('pan_verified', 0))],
        ['Face Match Verification', str(analytics_data.get('face_verified', 0))],
        ['Video KYC Sessions', str(analytics_data.get('video_kyc_required', 0))],
    ]
    
    ver_table = Table(ver_stats_data, colWidths=[3.5*inch, 3.5*inch])
    ver_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HDFC_BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(ver_table)
    
    # Footer
    elements.append(Spacer(1, 40))
    elements.append(Paragraph(
        "© HDFC Bank Digital KYC System - Confidential Analytics Report",
        ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey, alignment=TA_CENTER)
    ))
    
    doc.build(elements)
    buffer.seek(0)
    return buffer


print("✅ Export Reports module loaded successfully!")
