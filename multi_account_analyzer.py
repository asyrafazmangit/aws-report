#!/usr/bin/env python3
"""
Multi-Account AWS Well-Architected Framework Analyzer
Analyzes all AWS accounts in an organization against Well-Architected pillars
"""

import boto3
import json
import pandas as pd
from datetime import datetime
from collections import defaultdict
import concurrent.futures
from aws_well_architected_analyzer import WellArchitectedAnalyzer
import warnings
warnings.filterwarnings('ignore')

class MultiAccountAnalyzer:
    def __init__(self, master_region='ap-southeast-1'):
        self.master_region = master_region
        self.master_session = boto3.Session(region_name=master_region)
        self.all_findings = defaultdict(lambda: defaultdict(list))
        self.account_info = {}
        
    def get_organization_accounts(self):
        """Get all accounts in the organization"""
        print("🏢 Discovering organization accounts...")
        
        try:
            org_client = self.master_session.client('organizations')
            accounts = org_client.list_accounts()['Accounts']
            
            active_accounts = [acc for acc in accounts if acc['Status'] == 'ACTIVE']
            print(f"✅ Found {len(active_accounts)} active accounts")
            
            for account in active_accounts:
                self.account_info[account['Id']] = {
                    'name': account['Name'],
                    'email': account['Email'],
                    'status': account['Status']
                }
            
            return [acc['Id'] for acc in active_accounts]
            
        except Exception as e:
            print(f"⚠️ Error accessing Organizations: {str(e)}")
            print("📝 Falling back to current account only")
            
            # Fallback to current account
            sts = self.master_session.client('sts')
            current_account = sts.get_caller_identity()['Account']
            self.account_info[current_account] = {
                'name': 'Current Account',
                'email': 'N/A',
                'status': 'ACTIVE'
            }
            return [current_account]
    
    def assume_role_session(self, account_id, role_name='OrganizationAccountAccessRole'):
        """Create session for target account using cross-account role"""
        try:
            sts = self.master_session.client('sts')
            role_arn = f"arn:aws:iam::{account_id}:role/{role_name}"
            
            response = sts.assume_role(
                RoleArn=role_arn,
                RoleSessionName=f"WellArchitectedAnalysis-{account_id}"
            )
            
            credentials = response['Credentials']
            return boto3.Session(
                aws_access_key_id=credentials['AccessKeyId'],
                aws_secret_access_key=credentials['SecretAccessKey'],
                aws_session_token=credentials['SessionToken'],
                region_name=self.master_region
            )
        except Exception as e:
            print(f"⚠️ Cannot assume role for account {account_id}: {str(e)}")
            return None
    
    def analyze_account(self, account_id):
        """Analyze a single account"""
        print(f"🔍 Analyzing account: {account_id} ({self.account_info[account_id]['name']})")
        
        try:
            # Try to assume role for cross-account access
            if account_id != self.master_session.client('sts').get_caller_identity()['Account']:
                session = self.assume_role_session(account_id)
                if not session:
                    return None
            else:
                session = self.master_session
            
            # Create analyzer with account-specific session
            analyzer = WellArchitectedAnalyzer(region=self.master_region)
            analyzer.session = session
            
            # Run analysis
            analyzer._collect_resources()
            analyzer._analyze_operational_excellence()
            analyzer._analyze_security()
            analyzer._analyze_reliability()
            analyzer._analyze_performance_efficiency()
            analyzer._analyze_cost_optimization()
            analyzer._analyze_sustainability()
            
            # Store findings
            self.all_findings[account_id] = analyzer.findings
            
            total_findings = sum(len(findings) for findings in analyzer.findings.values())
            print(f"✅ Account {account_id}: {total_findings} findings")
            
            return {
                'account_id': account_id,
                'findings': analyzer.findings,
                'resources': analyzer.resources
            }
            
        except Exception as e:
            print(f"❌ Error analyzing account {account_id}: {str(e)}")
            return None
    
    def analyze_all_accounts(self):
        """Analyze all accounts in parallel"""
        print("🚀 Starting multi-account Well-Architected analysis...")
        
        account_ids = self.get_organization_accounts()
        results = []
        
        # Analyze accounts in parallel (limited concurrency)
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
            future_to_account = {
                executor.submit(self.analyze_account, account_id): account_id 
                for account_id in account_ids
            }
            
            for future in concurrent.futures.as_completed(future_to_account):
                result = future.result()
                if result:
                    results.append(result)
        
        return self._generate_consolidated_report(results)
    
    def _generate_consolidated_report(self, results):
        """Generate consolidated multi-account report"""
        print("📋 Generating consolidated multi-account report...")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Consolidated summary data
        consolidated_summary = []
        account_summaries = []
        
        for result in results:
            account_id = result['account_id']
            account_name = self.account_info[account_id]['name']
            
            account_total = 0
            pillar_summary = {}
            
            for pillar, findings in result['findings'].items():
                high_count = len([f for f in findings if f['severity'] == 'HIGH'])
                medium_count = len([f for f in findings if f['severity'] == 'MEDIUM'])
                low_count = len([f for f in findings if f['severity'] == 'LOW'])
                total_count = len(findings)
                account_total += total_count
                
                pillar_summary[pillar] = {
                    'high': high_count,
                    'medium': medium_count,
                    'low': low_count,
                    'total': total_count
                }
            
            account_summaries.append({
                'Account ID': account_id,
                'Account Name': account_name,
                'Total Findings': account_total,
                'High Risk': sum(p['high'] for p in pillar_summary.values()),
                'Medium Risk': sum(p['medium'] for p in pillar_summary.values()),
                'Low Risk': sum(p['low'] for p in pillar_summary.values())
            })
        
        # Pillar-wise consolidated summary
        pillar_totals = defaultdict(lambda: {'high': 0, 'medium': 0, 'low': 0, 'total': 0})
        
        for result in results:
            for pillar, findings in result['findings'].items():
                pillar_totals[pillar]['high'] += len([f for f in findings if f['severity'] == 'HIGH'])
                pillar_totals[pillar]['medium'] += len([f for f in findings if f['severity'] == 'MEDIUM'])
                pillar_totals[pillar]['low'] += len([f for f in findings if f['severity'] == 'LOW'])
                pillar_totals[pillar]['total'] += len(findings)
        
        for pillar, counts in pillar_totals.items():
            consolidated_summary.append({
                'Pillar': pillar.replace('_', ' ').title(),
                'High Risk': counts['high'],
                'Medium Risk': counts['medium'],
                'Low Risk': counts['low'],
                'Total Findings': counts['total']
            })
        
        # Generate Excel report
        excel_filename = f"multi_account_well_architected_report_{timestamp}.xlsx"
        with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
            pd.DataFrame(consolidated_summary).to_excel(writer, sheet_name='Organization Summary', index=False)
            pd.DataFrame(account_summaries).to_excel(writer, sheet_name='Account Summary', index=False)
            
            for result in results:
                account_id = result['account_id']
                account_name = self.account_info[account_id]['name'][:15]
                
                account_findings = []
                for pillar, findings in result['findings'].items():
                    for finding in findings:
                        account_findings.append({
                            'Pillar': pillar.replace('_', ' ').title(),
                            'Severity': finding['severity'],
                            'Finding': finding['finding'],
                            'Recommendation': finding['recommendation']
                        })
                
                if account_findings:
                    sheet_name = f"{account_id[-4:]}_{account_name}"[:31]
                    pd.DataFrame(account_findings).to_excel(writer, sheet_name=sheet_name, index=False)
        
        # Print summary
        total_accounts = len(results)
        total_findings = sum(row['Total Findings'] for row in account_summaries)
        
        print(f"\n{'='*70}")
        print("MULTI-ACCOUNT WELL-ARCHITECTED ANALYSIS SUMMARY")
        print(f"{'='*70}")
        print(f"Analysis completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"Accounts analyzed: {total_accounts}")
        print(f"Total findings: {total_findings}")
        print(f"\nFindings by pillar:")
        
        for row in consolidated_summary:
            print(f"  {row['Pillar']}: {row['Total Findings']} findings "
                  f"(High: {row['High Risk']}, Medium: {row['Medium Risk']}, Low: {row['Low Risk']})")
        
        print(f"\nTop accounts by findings:")
        sorted_accounts = sorted(account_summaries, key=lambda x: x['Total Findings'], reverse=True)
        for account in sorted_accounts[:5]:
            print(f"  {account['Account Name']} ({account['Account ID']}): {account['Total Findings']} findings")
        
        print(f"\n📊 Report generated: {excel_filename}")
        
        return {
            'consolidated_summary': consolidated_summary,
            'account_summaries': account_summaries,
            'excel_file': excel_filename,
            'total_accounts': total_accounts,
            'total_findings': total_findings
        }

def main():
    """Main execution function"""
    print("🏢 Multi-Account AWS Well-Architected Framework Analyzer")
    print("=" * 60)
    
    try:
        analyzer = MultiAccountAnalyzer()
        results = analyzer.analyze_all_accounts()
        
        print(f"\n✅ Multi-account analysis completed!")
        print(f"📁 Report generated: {results['excel_file']}")
        
        if results['total_findings'] == 0:
            print("🎉 No issues found across all accounts!")
        else:
            print(f"⚠️ Found {results['total_findings']} findings across {results['total_accounts']} accounts")
            print("📋 Review the Excel report for detailed recommendations")
        
    except Exception as e:
        print(f"❌ Error during multi-account analysis: {str(e)}")

if __name__ == "__main__":
    main()