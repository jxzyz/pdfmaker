from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from io import BytesIO
import os


def generate_simple_pdf(name, birth_date, output_path):
    """
    生成简易 PDF 文件
    
    :param name: 姓名
    :param birth_date: 出生日期
    :param output_path: 输出文件路径
    :return: 文件路径
    """
    # 创建 PDF 对象
    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4
    
    # 尝试注册中文字体（如果有的话）
    try:
        # 常见系统中文字体路径
        font_paths = [
            '/System/Library/Fonts/STHeiti Light.ttc',  # macOS
            'C:/Windows/Fonts/simhei.ttf',  # Windows
            '/usr/share/fonts/chinese/TrueType/simhei.ttf',  # Linux
        ]
        
        font_registered = False
        for font_path in font_paths:
            if os.path.exists(font_path):
                pdfmetrics.registerFont(TTFont('Chinese', font_path))
                font_registered = True
                break
        
        if font_registered:
            font_name = 'Chinese'
        else:
            font_name = 'Helvetica'  #  fallback 到英文字体
    except Exception as e:
        font_name = 'Helvetica'
    
    # 标题
    c.setFont(font_name, 24)
    c.drawCentredString(width / 2, height - 3 * cm, "PDF 生成服务")
    
    # 副标题
    c.setFont(font_name, 12)
    c.drawCentredString(width / 2, height - 4 * cm, "个人信息证明")
    
    # 绘制横线
    c.setStrokeColor(colors.lightgrey)
    c.line(2 * cm, height - 4.5 * cm, width - 2 * cm, height - 4.5 * cm)
    
    # 内容区域
    c.setFont(font_name, 14)
    y_position = height - 6 * cm
    
    # 姓名
    c.drawString(3 * cm, y_position, f"姓名：{name}")
    y_position -= 1.5 * cm
    
    # 出生日期
    c.drawString(3 * cm, y_position, f"出生日期：{birth_date}")
    y_position -= 1.5 * cm
    
    # 生成时间
    from datetime import datetime
    generated_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    c.drawString(3 * cm, y_position, f"生成时间：{generated_time}")
    y_position -= 2 * cm
    
    # 底部说明
    c.setFont(font_name, 10)
    c.setFillColor(colors.grey)
    c.drawCentredString(width / 2, 3 * cm, "此文档由 PDFMaker 系统自动生成")
    
    # 保存文件
    c.save()
    
    return output_path


def generate_pdf_with_table(data_dict, output_path):
    """
    生成带表格的 PDF（更复杂的格式）
    
    :param data_dict: 数据字典
    :param output_path: 输出文件路径
    :return: 文件路径
    """
    doc = SimpleDocTemplate(output_path, pagesize=A4)
    elements = []
    
    # 样式
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        name='CenterTitle',
        parent=styles['Heading1'],
        fontSize=24,
        alignment=1,  # 居中
        spaceAfter=30
    )
    
    normal_style = ParagraphStyle(
        name='CustomNormal',
        parent=styles['Normal'],
        fontSize=12,
        leading=20  # 行间距
    )
    
    # 标题
    elements.append(Paragraph("个人信息表", title_style))
    elements.append(Spacer(1, 0.5 * cm))
    
    # 表格数据
    table_data = []
    for key, value in data_dict.items():
        table_data.append([key, value])
    
    # 创建表格
    table = Table(table_data, colWidths=[4 * cm, 10 * cm])
    
    # 表格样式
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 12),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.beige]),
    ]))
    
    elements.append(table)
    elements.append(Spacer(1, 2 * cm))
    
    # 底部信息
    from datetime import datetime
    generated_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    elements.append(Paragraph(f"生成时间：{generated_time}", normal_style))
    elements.append(Spacer(1, 0.5 * cm))
    elements.append(Paragraph("此文档由 PDFMaker 系统自动生成", normal_style))
    
    # 构建 PDF
    doc.build(elements)
    
    return output_path
