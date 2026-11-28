from fpdf import FPDF

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, 'INVOICE #9092', 0, 1, 'R')
        self.ln(10)

def create_test_pdf():
    pdf = PDF()
    pdf.add_page()
    
    # Vendor Info
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Ramesh Industrial Traders', 0, 1)
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 5, '123, MIDC Industrial Area, Pune, MH', 0, 1)
    pdf.cell(0, 5, 'GSTIN: 27ABCDE1234F1Z5', 0, 1)
    pdf.cell(0, 5, 'Date: 2024-03-15', 0, 1)
    
    pdf.ln(20)
    
    # Table Header
    pdf.set_font('Arial', 'B', 10)
    pdf.set_fill_color(200, 220, 255)
    pdf.cell(80, 10, 'Item Description', 1, 0, 'C', 1)
    pdf.cell(40, 10, 'Model No.', 1, 0, 'C', 1)
    pdf.cell(20, 10, 'Qty', 1, 0, 'C', 1)
    pdf.cell(25, 10, 'Unit Price', 1, 0, 'C', 1)
    pdf.cell(25, 10, 'Total', 1, 1, 'C', 1)
    
    # Table Rows (The Data needed for testing)
    pdf.set_font('Arial', '', 10)
    
    items = [
        ("SKF Deep Groove Ball Bearing", "6305-2RS1", "50", "450.00", "22,500.00"),
        ("Shell Tellus S2 V 46 Hydraulic Oil", "20L Bucket", "5", "8500.00", "42,500.00"),
        ("Industrial V-Belt", "B-52", "100", "320.00", "32,000.00"),
    ]
    
    for item in items:
        pdf.cell(80, 10, item[0], 1)
        pdf.cell(40, 10, item[1], 1)
        pdf.cell(20, 10, item[2], 1, 0, 'C')
        pdf.cell(25, 10, item[3], 1, 0, 'R')
        pdf.cell(25, 10, item[4], 1, 1, 'R')
        
    pdf.ln(10)
    
    # Total
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(165, 10, 'Grand Total:', 0, 0, 'R')
    pdf.cell(25, 10, '97,000.00', 0, 1, 'R')

    pdf.output('test_invoice.pdf')
    print("✅ Created test_invoice.pdf successfully!")

if __name__ == "__main__":
    create_test_pdf()