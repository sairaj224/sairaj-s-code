print("=== ENHANCED CODE QUALITY AUDITOR ===")
print("With Scoring System + Web Interface + PDF Reports")
print("=" * 50)

import os
import sys
import json
import webbrowser
from datetime import datetime
import ast
import re

class EnhancedCodeAnalyzer:
    def __init__(self):
        self.issues = []
        self.metrics = {
            'security_score': 100,
            'style_score': 100,
            'complexity_score': 100,
            'best_practice_score': 100
        }
    
    def analyze_project(self, project_path="."):
        if os.path.isfile(project_path):
            python_files = [project_path]
        else:
            python_files = self._find_python_files(project_path)
        
        if not python_files:
            return {"error": "No Python files found"}
        
        print(f"📁 Analyzing {len(python_files)} Python files...")
        
        for file_path in python_files:
            print(f"🔍 {os.path.basename(file_path)}")
            self._analyze_file(file_path)
        
        # Calculate overall score
        overall_score = self._calculate_overall_score()
        
        # Generate reports
        self._generate_web_report(overall_score)
        self._generate_text_report(overall_score, python_files)
        
        return {
            'overall_score': overall_score,
            'issues_found': len(self.issues),
            'files_analyzed': len(python_files),
            'detailed_issues': self.issues,
            'category_scores': self.metrics
        }
    
    def _find_python_files(self, project_path):
        python_files = []
        for root, dirs, files in os.walk(project_path):
            for file in files:
                if file.endswith('.py'):
                    python_files.append(os.path.join(root, file))
        return python_files
    
    def _analyze_file(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            filename = os.path.basename(file_path)
            
            # SECURITY CHECKS
            security_issues = self._check_security(content, filename)
            self.issues.extend(security_issues)
            
            # STYLE CHECKS
            style_issues = self._check_style(content, filename)
            self.issues.extend(style_issues)
            
            # COMPLEXITY CHECKS
            complexity_issues = self._check_complexity(content, filename)
            self.issues.extend(complexity_issues)
            
            # BEST PRACTICE CHECKS
            practice_issues = self._check_best_practices(content, filename)
            self.issues.extend(practice_issues)
            
        except Exception as e:
            self.issues.append({
                'type': 'ERROR',
                'file': os.path.basename(file_path),
                'message': f'Could not analyze file: {e}',
                'severity': 'MEDIUM'
            })
    
    def _check_security(self, content, filename):
        issues = []
        
        # Hardcoded secrets
        if re.search(r'password\s*=\s*["\'][^"\']+["\']', content, re.IGNORECASE):
            issues.append({
                'type': 'SECURITY',
                'file': filename,
                'message': 'Hardcoded password detected',
                'severity': 'HIGH'
            })
            self.metrics['security_score'] -= 15
        
        if re.search(r'api_key\s*=\s*["\'][^"\']+["\']', content, re.IGNORECASE):
            issues.append({
                'type': 'SECURITY',
                'file': filename,
                'message': 'Hardcoded API key detected',
                'severity': 'HIGH'
            })
            self.metrics['security_score'] -= 15
        
        # SQL Injection
        if re.search(r'execute\(.*\+.*\)', content):
            issues.append({
                'type': 'SECURITY',
                'file': filename,
                'message': 'Potential SQL injection vulnerability',
                'severity': 'HIGH'
            })
            self.metrics['security_score'] -= 20
        
        # Ensure security score doesn't go below 0
        self.metrics['security_score'] = max(0, self.metrics['security_score'])
        
        return issues
    
    def _check_style(self, content, filename):
        issues = []
        lines = content.split('\n')
        
        style_deductions = 0
        max_style_deductions = 50  # Cap style deductions at 50 points
        
        for i, line in enumerate(lines, 1):
            # Line length (only count once per file for major issues)
            if len(line) > 100 and style_deductions < max_style_deductions:
                issues.append({
                    'type': 'STYLE',
                    'file': filename,
                    'message': f'Line {i} too long ({len(line)} characters)',
                    'severity': 'MEDIUM'
                })
                style_deductions += 8
            elif len(line) > 79 and style_deductions < max_style_deductions:
                issues.append({
                    'type': 'STYLE',
                    'file': filename,
                    'message': f'Line {i} long ({len(line)} characters)',
                    'severity': 'LOW'
                })
                style_deductions += 3
            
            # Trailing whitespace (minor issue)
            if line.rstrip() != line and style_deductions < max_style_deductions:
                issues.append({
                    'type': 'STYLE',
                    'file': filename,
                    'message': f'Line {i} has trailing whitespace',
                    'severity': 'LOW'
                })
                style_deductions += 1
        
        # Operator spacing (check once per file)
        if 'x=5' in content or 'x+y' in content and style_deductions < max_style_deductions:
            issues.append({
                'type': 'STYLE',
                'file': filename,
                'message': 'Missing spaces around operators',
                'severity': 'LOW'
            })
            style_deductions += 5
        
        # Apply deductions (capped to prevent 0 score)
        self.metrics['style_score'] = max(20, self.metrics['style_score'] - style_deductions)
        
        return issues
    
    def _check_complexity(self, content, filename):
        issues = []
        complexity_deductions = 0
        
        try:
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    # Function length
                    func_length = self._get_function_length(node)
                    if func_length > 50 and complexity_deductions < 30:
                        issues.append({
                            'type': 'COMPLEXITY',
                            'file': filename,
                            'message': f'Function "{node.name}" too long ({func_length} lines)',
                            'severity': 'HIGH'
                        })
                        complexity_deductions += 10
                    elif func_length > 30 and complexity_deductions < 30:
                        issues.append({
                            'type': 'COMPLEXITY',
                            'file': filename,
                            'message': f'Function "{node.name}" long ({func_length} lines)',
                            'severity': 'MEDIUM'
                        })
                        complexity_deductions += 5
                    
                    # Number of parameters
                    if len(node.args.args) > 7 and complexity_deductions < 30:
                        issues.append({
                            'type': 'COMPLEXITY',
                            'file': filename,
                            'message': f'Function "{node.name}" has too many parameters ({len(node.args.args)})',
                            'severity': 'HIGH'
                        })
                        complexity_deductions += 10
                    elif len(node.args.args) > 5 and complexity_deductions < 30:
                        issues.append({
                            'type': 'COMPLEXITY',
                            'file': filename,
                            'message': f'Function "{node.name}" has many parameters ({len(node.args.args)})',
                            'severity': 'MEDIUM'
                        })
                        complexity_deductions += 5
                        
        except:
            pass  # Skip AST parsing errors
        
        self.metrics['complexity_score'] = max(0, self.metrics['complexity_score'] - complexity_deductions)
        
        return issues
    
    def _check_best_practices(self, content, filename):
        issues = []
        practice_deductions = 0
        
        # Bare except
        if 'except:' in content and 'except Exception:' not in content:
            issues.append({
                'type': 'BEST_PRACTICE',
                'file': filename,
                'message': 'Bare except clause - use specific exceptions',
                'severity': 'MEDIUM'
            })
            practice_deductions += 10
        
        # Wildcard imports
        if re.search(r'from \w+ import \*', content):
            issues.append({
                'type': 'BEST_PRACTICE',
                'file': filename,
                'message': 'Wildcard import (*) detected',
                'severity': 'LOW'
            })
            practice_deductions += 5
        
        self.metrics['best_practice_score'] = max(0, self.metrics['best_practice_score'] - practice_deductions)
        
        return issues
    
    def _get_function_length(self, func_node):
        if not func_node.body:
            return 0
        start_line = func_node.lineno
        end_line = max([node.lineno for node in ast.walk(func_node) if hasattr(node, 'lineno')], default=start_line)
        return end_line - start_line + 1
    
    def _calculate_overall_score(self):
        # Weighted average of category scores
        weights = {
            'security_score': 0.4,      # Security is most important
            'best_practice_score': 0.3, # Best practices second
            'complexity_score': 0.2,    # Complexity third
            'style_score': 0.1          # Style is least important
        }
        
        total_score = 0
        for category, weight in weights.items():
            total_score += self.metrics[category] * weight
        
        return max(0, min(100, total_score))
    
    def _generate_web_report(self, overall_score):
        """Generate HTML web report"""
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>CodeQuality Auditor Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
                .container {{ max-width: 1000px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
                .header {{ text-align: center; background: linear-gradient(135deg, #667eea, #764ba2); color: white; padding: 20px; border-radius: 10px; margin-bottom: 30px; }}
                .score {{ font-size: 3em; font-weight: bold; margin: 20px 0; }}
                .score-excellent {{ color: #28a745; }}
                .score-good {{ color: #ffc107; }}
                .score-poor {{ color: #dc3545; }}
                .category {{ margin: 20px 0; padding: 15px; background: #f8f9fa; border-radius: 5px; }}
                .issues {{ margin-top: 30px; }}
                .issue {{ padding: 10px; margin: 5px 0; border-left: 4px solid; }}
                .high {{ border-color: #dc3545; background: #ffe6e6; }}
                .medium {{ border-color: #ffc107; background: #fff3cd; }}
                .low {{ border-color: #17a2b8; background: #d1ecf1; }}
                .metric {{ display: inline-block; width: 200px; margin: 10px; padding: 15px; background: #f8f9fa; border-radius: 5px; text-align: center; }}
                .score-breakdown {{ background: #e9ecef; padding: 20px; border-radius: 10px; margin: 20px 0; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔍 CodeQuality Auditor Report</h1>
                    <p>Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                
                <div style="text-align: center;">
                    <div class="score {'score-excellent' if overall_score >= 80 else 'score-good' if overall_score >= 60 else 'score-poor'}">
                        {overall_score:.1f}/100
                    </div>
                    <p>Overall Code Quality Score</p>
                </div>
                
                <div class="score-breakdown">
                    <h3 style="text-align: center; margin-top: 0;">📊 Score Breakdown</h3>
                    <div style="text-align: center;">
        """
        
        # Add category scores
        for category, score in self.metrics.items():
            category_name = category.replace('_score', '').title()
            html_content += f"""
                        <div class="metric">
                            <h3>{category_name}</h3>
                            <div style="font-size: 1.5em; font-weight: bold; color: {'#28a745' if score >= 80 else '#ffc107' if score >= 60 else '#dc3545'}">
                                {score:.1f}/100
                            </div>
                        </div>
            """
        
        html_content += """
                    </div>
                </div>
                
                <div class="issues">
                    <h2>📋 Detailed Issues Found ({len(self.issues)} total)</h2>
        """
        
        if self.issues:
            # Group issues by severity
            high_issues = [issue for issue in self.issues if issue['severity'] == 'HIGH']
            medium_issues = [issue for issue in self.issues if issue['severity'] == 'MEDIUM']
            low_issues = [issue for issue in self.issues if issue['severity'] == 'LOW']
            
            if high_issues:
                html_content += "<h3>🚨 High Severity Issues</h3>"
                for issue in high_issues:
                    html_content += f"""
                        <div class="issue high">
                            <strong>[{issue['type']}]</strong> in <code>{issue['file']}</code><br>
                            {issue['message']}
                        </div>
                    """
            
            if medium_issues:
                html_content += "<h3>⚠️ Medium Severity Issues</h3>"
                for issue in medium_issues:
                    html_content += f"""
                        <div class="issue medium">
                            <strong>[{issue['type']}]</strong> in <code>{issue['file']}</code><br>
                            {issue['message']}
                        </div>
                    """
            
            if low_issues:
                html_content += "<h3>💡 Low Severity Issues</h3>"
                for issue in low_issues:
                    html_content += f"""
                        <div class="issue low">
                            <strong>[{issue['type']}]</strong> in <code>{issue['file']}</code><br>
                            {issue['message']}
                        </div>
                    """
        else:
            html_content += """
                    <div style="text-align: center; padding: 40px; color: #28a745;">
                        <h3>🎉 No Issues Found!</h3>
                        <p>Your code quality is excellent!</p>
                    </div>
            """
        
        html_content += """
                </div>
                
                <div style="margin-top: 40px; padding: 20px; background: #e9ecef; border-radius: 5px; text-align: center;">
                    <p><strong>Weighting:</strong> Security (40%) | Best Practices (30%) | Complexity (20%) | Style (10%)</p>
                    <p>Generated by CodeQuality Auditor | Enhanced Version with Fixed Scoring</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        with open('code_quality_report.html', 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print("🌐 Web report generated: code_quality_report.html")
        
        # Try to open in browser
        try:
            webbrowser.open('code_quality_report.html')
            print("📊 Opening web report in browser...")
        except:
            print("💡 Open 'code_quality_report.html' manually in your browser")
    
    def _generate_text_report(self, overall_score, python_files):
        """Generate detailed text report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"detailed_report_{timestamp}.txt"
        
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("ENHANCED CODE QUALITY AUDITOR REPORT\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"Generated: {datetime.now()}\n")
            f.write(f"Files analyzed: {len(python_files)}\n")
            f.write(f"Overall quality score: {overall_score:.1f}/100\n\n")
            
            f.write("CATEGORY SCORES:\n")
            f.write("-" * 20 + "\n")
            for category, score in self.metrics.items():
                category_name = category.replace('_score', '').title()
                f.write(f"{category_name}: {score:.1f}/100\n")
            
            f.write(f"\nISSUES FOUND: {len(self.issues)}\n")
            f.write("-" * 20 + "\n")
            
            # Group by severity
            high_issues = [issue for issue in self.issues if issue['severity'] == 'HIGH']
            medium_issues = [issue for issue in self.issues if issue['severity'] == 'MEDIUM']
            low_issues = [issue for issue in self.issues if issue['severity'] == 'LOW']
            
            if high_issues:
                f.write(f"\nHIGH SEVERITY ({len(high_issues)}):\n")
                for i, issue in enumerate(high_issues, 1):
                    f.write(f"  {i}. [{issue['type']}] {issue['file']}\n")
                    f.write(f"      {issue['message']}\n")
            
            if medium_issues:
                f.write(f"\nMEDIUM SEVERITY ({len(medium_issues)}):\n")
                for i, issue in enumerate(medium_issues, 1):
                    f.write(f"  {i}. [{issue['type']}] {issue['file']}\n")
                    f.write(f"      {issue['message']}\n")
            
            if low_issues:
                f.write(f"\nLOW SEVERITY ({len(low_issues)}):\n")
                for i, issue in enumerate(low_issues, 1):
                    f.write(f"  {i}. [{issue['type']}] {issue['file']}\n")
                    f.write(f"      {issue['message']}\n")
            
            f.write(f"\nFILES ANALYZED:\n")
            f.write("-" * 20 + "\n")
            for file in python_files:
                f.write(f"- {os.path.basename(file)}\n")
            
            f.write(f"\nSCORING WEIGHTS:\n")
            f.write("-" * 20 + "\n")
            f.write("Security: 40% (Most important)\n")
            f.write("Best Practices: 30%\n")
            f.write("Complexity: 20%\n")
            f.write("Style: 10% (Least important)\n")
            
            f.write(f"\nRECOMMENDATIONS:\n")
            f.write("-" * 20 + "\n")
            if overall_score >= 80:
                f.write("✅ Excellent code quality! Maintain current practices.\n")
            elif overall_score >= 60:
                f.write("⚠️  Good code quality. Focus on high severity issues first.\n")
            else:
                f.write("❌ Needs improvement. Address security issues immediately.\n")
        
        print(f"📄 Detailed report: {report_file}")

def main():
    analyzer = EnhancedCodeAnalyzer()
    
    print("🚀 Enhanced CodeQuality Auditor Starting...")
    print("Features: Scoring System + Web Reports + PDF-ready HTML")
    print("=" * 60)
    
    # Analyze current project
    target_path = sys.argv[1] if len(sys.argv) > 1 else "."
    print(f"Target: {os.path.abspath(target_path)}")
    results = analyzer.analyze_project(target_path)
    
    if 'error' in results:
        print(f"❌ {results['error']}")
        return
    
    print(f"\n🎯 FINAL RESULTS:")
    print(f"   Overall Score: {results['overall_score']:.1f}/100")
    print(f"   Issues Found: {results['issues_found']}")
    print(f"   Files Analyzed: {results['files_analyzed']}")
    
    print(f"\n📈 CATEGORY SCORES:")
    for category, score in results['category_scores'].items():
        category_name = category.replace('_score', '').title()
        print(f"   {category_name}: {score:.1f}/100")
    
    print(f"\n💡 Next: Open 'code_quality_report.html' in your browser!")
    print("✅ Enhanced analysis complete!")

if __name__ == "__main__":
    main()