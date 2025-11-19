#!/usr/bin/env python3
"""
AWS Well-Architected Framework Resource Analyzer
Analyzes AWS resources against the 6 pillars of Well-Architected Framework
"""

import boto3
import json
import pandas as pd
from datetime import datetime, timedelta
import os
from collections import defaultdict
import warnings
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
warnings.filterwarnings('ignore')

class WellArchitectedAnalyzer:
    def __init__(self, region='ap-southeast-1'):
        self.region = region
        self.session = boto3.Session(region_name=region)
        self.findings = defaultdict(list)
        self.resources = {}
        
    def analyze_all_pillars(self):
        """Analyze all 6 Well-Architected pillars"""
        print("🔍 Starting AWS Well-Architected Analysis...")
        
        # Collect resource data
        self._collect_resources()
        
        # Analyze each pillar
        self._analyze_operational_excellence()
        self._analyze_security()
        self._analyze_reliability()
        self._analyze_performance_efficiency()
        self._analyze_cost_optimization()
        self._analyze_sustainability()
        
        return self._generate_report()
    
    def _collect_resources(self):
        """Collect AWS resources for analysis"""
        print("📊 Collecting AWS resources...")
        
        try:
            # EC2 Resources
            ec2 = self.session.client('ec2')
            self.resources['instances'] = ec2.describe_instances()['Reservations']
            self.resources['volumes'] = ec2.describe_volumes()['Volumes']
            self.resources['security_groups'] = ec2.describe_security_groups()['SecurityGroups']
            self.resources['vpcs'] = ec2.describe_vpcs()['Vpcs']
            
            # S3 Resources
            s3 = self.session.client('s3')
            self.resources['buckets'] = s3.list_buckets()['Buckets']
            
            # RDS Resources
            rds = self.session.client('rds')
            self.resources['db_instances'] = rds.describe_db_instances()['DBInstances']
            
            # Lambda Resources
            lambda_client = self.session.client('lambda')
            self.resources['functions'] = lambda_client.list_functions()['Functions']
            
            # CloudWatch Alarms
            cloudwatch = self.session.client('cloudwatch')
            self.resources['alarms'] = cloudwatch.describe_alarms()['MetricAlarms']
            
            print("✅ Resource collection completed")
            
        except Exception as e:
            print(f"⚠️ Error collecting resources: {str(e)}")
    
    def _analyze_operational_excellence(self):
        """Analyze Operational Excellence pillar"""
        print("🔧 Analyzing Operational Excellence...")
        
        # Check for CloudWatch monitoring
        if not self.resources.get('alarms'):
            self.findings['operational_excellence'].append({
                'severity': 'HIGH',
                'finding': 'No CloudWatch alarms configured',
                'recommendation': 'Set up CloudWatch alarms for critical metrics',
                'pillar': 'Operational Excellence'
            })
        
        # Check EC2 instances for detailed monitoring
        for reservation in self.resources.get('instances', []):
            for instance in reservation['Instances']:
                if not instance.get('Monitoring', {}).get('State') == 'enabled':
                    self.findings['operational_excellence'].append({
                        'severity': 'MEDIUM',
                        'finding': f'EC2 instance {instance["InstanceId"]} lacks detailed monitoring',
                        'recommendation': 'Enable detailed monitoring for better observability',
                        'pillar': 'Operational Excellence'
                    })
        
        # Check for proper tagging
        untagged_resources = 0
        for reservation in self.resources.get('instances', []):
            for instance in reservation['Instances']:
                if not instance.get('Tags'):
                    untagged_resources += 1
        
        if untagged_resources > 0:
            self.findings['operational_excellence'].append({
                'severity': 'MEDIUM',
                'finding': f'{untagged_resources} EC2 instances without proper tags',
                'recommendation': 'Implement consistent tagging strategy for resource management',
                'pillar': 'Operational Excellence'
            })
    
    def _analyze_security(self):
        """Analyze Security pillar"""
        print("🔒 Analyzing Security...")
        
        # Check security groups for overly permissive rules
        for sg in self.resources.get('security_groups', []):
            for rule in sg.get('IpPermissions', []):
                for ip_range in rule.get('IpRanges', []):
                    if ip_range.get('CidrIp') == '0.0.0.0/0':
                        self.findings['security'].append({
                            'severity': 'HIGH',
                            'finding': f'Security group {sg["GroupId"]} allows access from 0.0.0.0/0',
                            'recommendation': 'Restrict access to specific IP ranges or security groups',
                            'pillar': 'Security'
                        })
        
        # Check S3 bucket encryption
        s3 = self.session.client('s3')
        for bucket in self.resources.get('buckets', []):
            try:
                encryption = s3.get_bucket_encryption(Bucket=bucket['Name'])
            except:
                self.findings['security'].append({
                    'severity': 'HIGH',
                    'finding': f'S3 bucket {bucket["Name"]} is not encrypted',
                    'recommendation': 'Enable server-side encryption for S3 buckets',
                    'pillar': 'Security'
                })
        
        # Check RDS encryption
        for db in self.resources.get('db_instances', []):
            if not db.get('StorageEncrypted', False):
                self.findings['security'].append({
                    'severity': 'HIGH',
                    'finding': f'RDS instance {db["DBInstanceIdentifier"]} is not encrypted',
                    'recommendation': 'Enable encryption at rest for RDS instances',
                    'pillar': 'Security'
                })
    
    def _analyze_reliability(self):
        """Analyze Reliability pillar"""
        print("🛡️ Analyzing Reliability...")
        
        # Check for multi-AZ deployments
        single_az_instances = 0
        for reservation in self.resources.get('instances', []):
            for instance in reservation['Instances']:
                if instance['State']['Name'] == 'running':
                    single_az_instances += 1
        
        # Check RDS Multi-AZ
        for db in self.resources.get('db_instances', []):
            if not db.get('MultiAZ', False):
                self.findings['reliability'].append({
                    'severity': 'MEDIUM',
                    'finding': f'RDS instance {db["DBInstanceIdentifier"]} is not Multi-AZ',
                    'recommendation': 'Enable Multi-AZ for high availability',
                    'pillar': 'Reliability'
                })
        
        # Check for automated backups
        for db in self.resources.get('db_instances', []):
            if db.get('BackupRetentionPeriod', 0) == 0:
                self.findings['reliability'].append({
                    'severity': 'HIGH',
                    'finding': f'RDS instance {db["DBInstanceIdentifier"]} has no automated backups',
                    'recommendation': 'Enable automated backups with appropriate retention period',
                    'pillar': 'Reliability'
                })
        
        # Check EBS volume snapshots
        volumes_without_snapshots = 0
        ec2 = self.session.client('ec2')
        for volume in self.resources.get('volumes', []):
            try:
                snapshots = ec2.describe_snapshots(
                    Filters=[{'Name': 'volume-id', 'Values': [volume['VolumeId']]}],
                    OwnerIds=['self']
                )
                if not snapshots['Snapshots']:
                    volumes_without_snapshots += 1
            except:
                volumes_without_snapshots += 1
        
        if volumes_without_snapshots > 0:
            self.findings['reliability'].append({
                'severity': 'MEDIUM',
                'finding': f'{volumes_without_snapshots} EBS volumes without recent snapshots',
                'recommendation': 'Implement regular EBS snapshot strategy',
                'pillar': 'Reliability'
            })
    
    def _analyze_performance_efficiency(self):
        """Analyze Performance Efficiency pillar"""
        print("⚡ Analyzing Performance Efficiency...")
        
        # Check instance types and generations
        old_generation_instances = 0
        for reservation in self.resources.get('instances', []):
            for instance in reservation['Instances']:
                instance_type = instance['InstanceType']
                if any(gen in instance_type for gen in ['t2.', 'm4.', 'c4.', 'r4.']):
                    old_generation_instances += 1
        
        if old_generation_instances > 0:
            self.findings['performance_efficiency'].append({
                'severity': 'MEDIUM',
                'finding': f'{old_generation_instances} instances using older generation types',
                'recommendation': 'Consider upgrading to newer generation instance types',
                'pillar': 'Performance Efficiency'
            })
        
        # Check EBS volume types
        gp2_volumes = 0
        for volume in self.resources.get('volumes', []):
            if volume['VolumeType'] == 'gp2':
                gp2_volumes += 1
        
        if gp2_volumes > 0:
            self.findings['performance_efficiency'].append({
                'severity': 'LOW',
                'finding': f'{gp2_volumes} volumes using gp2 instead of gp3',
                'recommendation': 'Consider migrating to gp3 for better price-performance',
                'pillar': 'Performance Efficiency'
            })
        
        # Check Lambda function configurations
        for func in self.resources.get('functions', []):
            if func.get('MemorySize', 0) < 512:
                self.findings['performance_efficiency'].append({
                    'severity': 'LOW',
                    'finding': f'Lambda function {func["FunctionName"]} has low memory allocation',
                    'recommendation': 'Consider increasing memory for better performance',
                    'pillar': 'Performance Efficiency'
                })
    
    def _analyze_cost_optimization(self):
        """Analyze Cost Optimization pillar"""
        print("💰 Analyzing Cost Optimization...")
        
        # Check for unattached EBS volumes
        unattached_volumes = 0
        total_unattached_size = 0
        for volume in self.resources.get('volumes', []):
            if volume['State'] == 'available':
                unattached_volumes += 1
                total_unattached_size += volume['Size']
        
        if unattached_volumes > 0:
            self.findings['cost_optimization'].append({
                'severity': 'MEDIUM',
                'finding': f'{unattached_volumes} unattached EBS volumes ({total_unattached_size} GB)',
                'recommendation': 'Delete unused EBS volumes to reduce costs',
                'pillar': 'Cost Optimization'
            })
        
        # Check for stopped instances (still incurring EBS costs)
        stopped_instances = 0
        for reservation in self.resources.get('instances', []):
            for instance in reservation['Instances']:
                if instance['State']['Name'] == 'stopped':
                    stopped_instances += 1
        
        if stopped_instances > 0:
            self.findings['cost_optimization'].append({
                'severity': 'LOW',
                'finding': f'{stopped_instances} stopped instances still incurring EBS costs',
                'recommendation': 'Consider terminating unused instances or using Spot instances',
                'pillar': 'Cost Optimization'
            })
        
        # Check S3 storage classes
        s3 = self.session.client('s3')
        for bucket in self.resources.get('buckets', []):
            try:
                lifecycle = s3.get_bucket_lifecycle_configuration(Bucket=bucket['Name'])
            except:
                self.findings['cost_optimization'].append({
                    'severity': 'LOW',
                    'finding': f'S3 bucket {bucket["Name"]} has no lifecycle policy',
                    'recommendation': 'Implement lifecycle policies to optimize storage costs',
                    'pillar': 'Cost Optimization'
                })
    
    def _analyze_sustainability(self):
        """Analyze Sustainability pillar"""
        print("🌱 Analyzing Sustainability...")
        
        # Check for right-sizing opportunities
        oversized_instances = 0
        for reservation in self.resources.get('instances', []):
            for instance in reservation['Instances']:
                instance_type = instance['InstanceType']
                if any(size in instance_type for size in ['xlarge', '2xlarge', '4xlarge']):
                    oversized_instances += 1
        
        if oversized_instances > 0:
            self.findings['sustainability'].append({
                'severity': 'MEDIUM',
                'finding': f'{oversized_instances} potentially oversized instances',
                'recommendation': 'Right-size instances to reduce carbon footprint',
                'pillar': 'Sustainability'
            })
        
        # Check for unused resources
        unused_resources = len([v for v in self.resources.get('volumes', []) if v['State'] == 'available'])
        if unused_resources > 0:
            self.findings['sustainability'].append({
                'severity': 'LOW',
                'finding': f'{unused_resources} unused EBS volumes consuming resources',
                'recommendation': 'Remove unused resources to improve sustainability',
                'pillar': 'Sustainability'
            })
        
        # Check for Graviton instances
        graviton_instances = 0
        total_instances = 0
        for reservation in self.resources.get('instances', []):
            for instance in reservation['Instances']:
                total_instances += 1
                if 'g' in instance['InstanceType'] and any(x in instance['InstanceType'] for x in ['6g', '7g']):
                    graviton_instances += 1
        
        if total_instances > 0 and graviton_instances / total_instances < 0.5:
            self.findings['sustainability'].append({
                'severity': 'LOW',
                'finding': f'Only {graviton_instances}/{total_instances} instances use Graviton processors',
                'recommendation': 'Consider Graviton-based instances for better energy efficiency',
                'pillar': 'Sustainability'
            })
    
    def _generate_report(self):
        """Generate comprehensive Well-Architected report in multiple formats"""
        print("📋 Generating Well-Architected reports...")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create summary data
        summary_data = []
        total_findings = 0
        
        for pillar, findings in self.findings.items():
            high_count = len([f for f in findings if f['severity'] == 'HIGH'])
            medium_count = len([f for f in findings if f['severity'] == 'MEDIUM'])
            low_count = len([f for f in findings if f['severity'] == 'LOW'])
            total_count = len(findings)
            total_findings += total_count
            
            summary_data.append({
                'Pillar': pillar.replace('_', ' ').title(),
                'High Risk': high_count,
                'Medium Risk': medium_count,
                'Low Risk': low_count,
                'Total Findings': total_count
            })
        
        # Create detailed findings data
        detailed_findings = []
        for pillar, findings in self.findings.items():
            for finding in findings:
                detailed_findings.append({
                    'Pillar': pillar.replace('_', ' ').title(),
                    'Severity': finding['severity'],
                    'Finding': finding['finding'],
                    'Recommendation': finding['recommendation']
                })
        
        # Generate all report formats
        excel_filename = self._generate_excel_report(summary_data, detailed_findings, timestamp)
        pdf_filename = self._generate_pdf_report(summary_data, detailed_findings, timestamp)
        pptx_filename = self._generate_pptx_report(summary_data, detailed_findings, timestamp)
        
        # Generate text summary
        print(f"\n{'='*60}")
        print("AWS WELL-ARCHITECTED ANALYSIS SUMMARY")
        print(f"{'='*60}")
        print(f"Analysis completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Total findings: {total_findings}")
        print(f"\nFindings by pillar:")
        
        for row in summary_data:
            print(f"  {row['Pillar']}: {row['Total Findings']} findings "
                  f"(High: {row['High Risk']}, Medium: {row['Medium Risk']}, Low: {row['Low Risk']})")
        
        print(f"\n📊 Reports generated:")
        print(f"  📈 Excel: {excel_filename}")
        print(f"  📄 PDF: {pdf_filename}")
        print(f"  🎯 PowerPoint: {pptx_filename}")
        
        return {
            'summary': summary_data,
            'detailed_findings': detailed_findings,
            'excel_file': excel_filename,
            'pdf_file': pdf_filename,
            'pptx_file': pptx_filename,
            'total_findings': total_findings
        }
    
    def _generate_excel_report(self, summary_data, detailed_findings, timestamp):
        """Generate Excel report"""
        excel_filename = f"aws_well_architected_report_{timestamp}.xlsx"
        with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
            pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
            pd.DataFrame(detailed_findings).to_excel(writer, sheet_name='Detailed Findings', index=False)
            
            for pillar, findings in self.findings.items():
                if findings:
                    pillar_data = [{
                        'Severity': f['severity'],
                        'Finding': f['finding'],
                        'Recommendation': f['recommendation']
                    } for f in findings]
                    sheet_name = pillar.replace('_', ' ').title()[:31]
                    pd.DataFrame(pillar_data).to_excel(writer, sheet_name=sheet_name, index=False)
        return excel_filename
    
    def _generate_pdf_report(self, summary_data, detailed_findings, timestamp):
        """Generate PDF report"""
        pdf_filename = f"aws_well_architected_report_{timestamp}.pdf"
        doc = SimpleDocTemplate(pdf_filename, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=24, spaceAfter=30)
        story.append(Paragraph("AWS Well-Architected Framework Analysis Report", title_style))
        story.append(Spacer(1, 20))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", styles['Heading2']))
        story.append(Paragraph(f"Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        story.append(Paragraph(f"Total Findings: {sum(row['Total Findings'] for row in summary_data)}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Summary Table
        table_data = [['Pillar', 'High Risk', 'Medium Risk', 'Low Risk', 'Total']]
        for row in summary_data:
            table_data.append([row['Pillar'], str(row['High Risk']), str(row['Medium Risk']), str(row['Low Risk']), str(row['Total Findings'])])
        
        table = Table(table_data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(table)
        story.append(PageBreak())
        
        # Detailed Findings by Pillar
        for pillar, findings in self.findings.items():
            if findings:
                story.append(Paragraph(pillar.replace('_', ' ').title(), styles['Heading2']))
                for finding in findings[:5]:  # Limit to top 5 findings per pillar
                    story.append(Paragraph(f"<b>Severity:</b> {finding['severity']}", styles['Normal']))
                    story.append(Paragraph(f"<b>Finding:</b> {finding['finding']}", styles['Normal']))
                    story.append(Paragraph(f"<b>Recommendation:</b> {finding['recommendation']}", styles['Normal']))
                    story.append(Spacer(1, 10))
                story.append(PageBreak())
        
        doc.build(story)
        return pdf_filename
    
    def _generate_pptx_report(self, summary_data, detailed_findings, timestamp):
        """Generate PowerPoint presentation"""
        pptx_filename = f"aws_well_architected_report_{timestamp}.pptx"
        prs = Presentation()
        
        # Title slide
        title_slide_layout = prs.slide_layouts[0]
        slide = prs.slides.add_slide(title_slide_layout)
        title = slide.shapes.title
        subtitle = slide.placeholders[1]
        title.text = "AWS Well-Architected Framework Analysis"
        subtitle.text = f"Analysis Report - {datetime.now().strftime('%Y-%m-%d')}"
        
        # Executive Summary slide
        bullet_slide_layout = prs.slide_layouts[1]
        slide = prs.slides.add_slide(bullet_slide_layout)
        title = slide.shapes.title
        title.text = "Executive Summary"
        content = slide.placeholders[1]
        tf = content.text_frame
        tf.text = f"Total Findings: {sum(row['Total Findings'] for row in summary_data)}"
        
        for row in summary_data:
            p = tf.add_paragraph()
            p.text = f"{row['Pillar']}: {row['Total Findings']} findings (H:{row['High Risk']}, M:{row['Medium Risk']}, L:{row['Low Risk']})"
            p.level = 1
        
        # Individual pillar slides
        for pillar, findings in self.findings.items():
            if findings:
                slide = prs.slides.add_slide(bullet_slide_layout)
                title = slide.shapes.title
                title.text = pillar.replace('_', ' ').title()
                content = slide.placeholders[1]
                tf = content.text_frame
                
                high_findings = [f for f in findings if f['severity'] == 'HIGH']
                if high_findings:
                    tf.text = "High Priority Issues:"
                    for finding in high_findings[:3]:  # Top 3 high priority
                        p = tf.add_paragraph()
                        p.text = finding['finding']
                        p.level = 1
                else:
                    tf.text = "No high priority issues found"
                
                # Add recommendations
                p = tf.add_paragraph()
                p.text = "Key Recommendations:"
                p.level = 0
                for finding in findings[:3]:
                    p = tf.add_paragraph()
                    p.text = finding['recommendation']
                    p.level = 1
        
        prs.save(pptx_filename)
        return pptx_filename

def main():
    """Main execution function"""
    print("🚀 AWS Well-Architected Framework Analyzer")
    print("=" * 50)
    
    try:
        analyzer = WellArchitectedAnalyzer()
        results = analyzer.analyze_all_pillars()
        
        print(f"\n✅ Analysis completed successfully!")
        print(f"📁 Reports generated:")
        print(f"  📊 Excel: {results['excel_file']}")
        print(f"  📄 PDF: {results['pdf_file']}")
        print(f"  🎯 PowerPoint: {results['pptx_file']}")
        
        if results['total_findings'] == 0:
            print("🎉 Congratulations! No issues found in your AWS environment.")
        else:
            print(f"⚠️  Found {results['total_findings']} findings that need attention.")
            print("📋 Please review the detailed reports for recommendations.")
        
    except Exception as e:
        print(f"❌ Error during analysis: {str(e)}")
        print("Please check your AWS credentials and permissions.")

if __name__ == "__main__":
    main()