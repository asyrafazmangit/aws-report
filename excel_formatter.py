#!/usr/bin/env python3
"""
Excel Report Formatter for Multi-Account Well-Architected Analysis
"""

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
import sys

def format_excel_report(filename):
    """Format existing Excel report with professional styling"""
    
    try:
        # Load the workbook
        wb = load_workbook(filename)
        
        # Define styles
        header_font = Font(bold=True, color="FFFFFF", size=12)
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        high_fill = PatternFill(start_color="FF6B6B", end_color="FF6B6B", fill_type="solid")
        medium_fill = PatternFill(start_color="FFE66D", end_color="FFE66D", fill_type="solid")
        low_fill = PatternFill(start_color="95E1D3", end_color="95E1D3", fill_type="solid")
        border = Border(left=Side(style='thin'), right=Side(style='thin'), 
                       top=Side(style='thin'), bottom=Side(style='thin'))
        center_align = Alignment(horizontal='center', vertical='center')
        wrap_align = Alignment(wrap_text=True, vertical='top')
        
        # Format each sheet
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            
            # Add title if it's a summary sheet
            if 'Summary' in sheet_name:
                ws.insert_rows(1)
                ws.insert_rows(1)
                if 'Organization' in sheet_name:
                    ws['A1'] = "AWS Well-Architected Framework - RWC Organization Analysis"
                else:
                    ws['A1'] = "Account-by-Account Analysis Summary"
                ws['A1'].font = Font(bold=True, size=16, color="366092")
                ws.merge_cells('A1:F1')
            
            # Format headers (find the header row)
            header_row = 1
            for row in range(1, 6):
                if ws.cell(row=row, column=1).value and 'Pillar' in str(ws.cell(row=row, column=1).value):
                    header_row = row
                    break
                elif ws.cell(row=row, column=1).value and 'Account' in str(ws.cell(row=row, column=1).value):
                    header_row = row
                    break
            
            # Style headers
            for col in range(1, ws.max_column + 1):
                cell = ws.cell(row=header_row, column=col)
                if cell.value:
                    cell.font = header_font
                    cell.fill = header_fill
                    cell.border = border
                    cell.alignment = center_align
            
            # Style data rows
            for row in range(header_row + 1, ws.max_row + 1):
                for col in range(1, ws.max_column + 1):
                    cell = ws.cell(row=row, column=col)
                    cell.border = border
                    
                    # Color code severity columns
                    if 'High' in str(ws.cell(row=header_row, column=col).value):
                        if cell.value and cell.value > 0:
                            cell.fill = high_fill
                            cell.font = Font(bold=True, color="FFFFFF")
                        cell.alignment = center_align
                    elif 'Medium' in str(ws.cell(row=header_row, column=col).value):
                        if cell.value and cell.value > 0:
                            cell.fill = medium_fill
                            cell.font = Font(bold=True)
                        cell.alignment = center_align
                    elif 'Low' in str(ws.cell(row=header_row, column=col).value):
                        if cell.value and cell.value > 0:
                            cell.fill = low_fill
                        cell.alignment = center_align
                    elif 'Severity' in str(ws.cell(row=header_row, column=col).value):
                        cell.alignment = center_align
                        if cell.value == 'HIGH':
                            cell.fill = high_fill
                            cell.font = Font(bold=True, color="FFFFFF")
                        elif cell.value == 'MEDIUM':
                            cell.fill = medium_fill
                            cell.font = Font(bold=True)
                        elif cell.value == 'LOW':
                            cell.fill = low_fill
                    else:
                        if 'Finding' in str(ws.cell(row=header_row, column=col).value) or 'Recommendation' in str(ws.cell(row=header_row, column=col).value):
                            cell.alignment = wrap_align
                        else:
                            cell.alignment = center_align
            
            # Set column widths
            if 'Organization' in sheet_name:
                ws.column_dimensions['A'].width = 25
                ws.column_dimensions['B'].width = 12
                ws.column_dimensions['C'].width = 15
                ws.column_dimensions['D'].width = 12
                ws.column_dimensions['E'].width = 15
            elif 'Account Summary' in sheet_name:
                ws.column_dimensions['A'].width = 15
                ws.column_dimensions['B'].width = 30
                ws.column_dimensions['C'].width = 15
                ws.column_dimensions['D'].width = 12
                ws.column_dimensions['E'].width = 15
                ws.column_dimensions['F'].width = 12
            else:
                # Individual account sheets
                ws.column_dimensions['A'].width = 20
                ws.column_dimensions['B'].width = 12
                ws.column_dimensions['C'].width = 45
                ws.column_dimensions['D'].width = 50
                
                # Set row heights for better readability
                for row in range(header_row + 1, ws.max_row + 1):
                    ws.row_dimensions[row].height = 30
        
        # Save the formatted workbook
        formatted_filename = filename.replace('.xlsx', '_formatted.xlsx')
        wb.save(formatted_filename)
        print(f"✅ Formatted Excel report saved as: {formatted_filename}")
        return formatted_filename
        
    except Exception as e:
        print(f"❌ Error formatting Excel report: {str(e)}")
        return None

if __name__ == "__main__":
    if len(sys.argv) > 1:
        filename = sys.argv[1]
        format_excel_report(filename)
    else:
        # Format the most recent report
        import glob
        import os
        
        files = glob.glob("multi_account_well_architected_report_*.xlsx")
        if files:
            latest_file = max(files, key=os.path.getctime)
            print(f"📊 Formatting latest report: {latest_file}")
            format_excel_report(latest_file)
        else:
            print("❌ No Excel reports found to format")