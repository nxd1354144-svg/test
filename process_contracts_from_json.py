import json
import csv
import os
import sys
from datetime import datetime

def extract_all_contracts_detailed(json_data):
    """
    从JSON数据中提取所有合同的详细信息
    """
    # 解析JSON数据
    if isinstance(json_data, str):
        data = json.loads(json_data)
    else:
        data = json_data
    
    # 提取合同数据
    contracts = data.get('data', {}).get('contracts', [])
    
    # 准备CSV字段
    csv_data = []
    
    print(f"总共找到 {len(contracts)} 条合同记录")
    
    for i, contract in enumerate(contracts):
        # 获取项目信息
        crm_project = contract.get('crm_project', {})
        
        # 基本合同信息
        contract_record = {
            '合同ID': contract.get('id', ''),
            'CRM合同ID': contract.get('crm_contract_id', ''),
            '项目ID': crm_project.get('crm_project_id', ''),
            '项目名称': crm_project.get('crm_project_name', ''),
            '合同名称': '',
            '客户公司名称': crm_project.get('company_name', ''),
            '客户行业': crm_project.get('company_industry', ''),
            '客户地区': crm_project.get('company_region_name', ''),
            '客户区域组': crm_project.get('company_region_group', ''),
            '签约日期': crm_project.get('sign_date', ''),
            '项目金额': crm_project.get('amount', ''),
            '项目金额区间': crm_project.get('amount_area', ''),
            '项目类型': crm_project.get('project_type', ''),
            '合同签署类型': crm_project.get('contract_sign_type', ''),
            '已开票总金额': crm_project.get('invoiced_total_amount', ''),
            '已付款金额': crm_project.get('already_paid', ''),
            '确认总金额': crm_project.get('confirmed_all_amount', ''),
            '合同公司名称': crm_project.get('contract_company_name', ''),
            '产品信息': '',
            '产品详情': ''
        }
        
        # 获取CRM合同信息
        crm_contract = contract.get('crm_contract', {})
        if crm_contract:
            contract_record['合同名称'] = crm_contract.get('name', '')
            # 如果项目中没有合同公司名称，则使用CRM合同中的
            if not contract_record['合同公司名称']:
                contract_record['合同公司名称'] = crm_contract.get('company_name', '')
        
        # 处理产品信息
        products = crm_project.get('crm_product', [])
        product_names = [product.get('product_name', '') for product in products]
        contract_record['产品信息'] = '; '.join(product_names)
        
        # 处理详细产品信息
        product_details = []
        for product in products:
            versions = product.get('versions', [])
            version_names = [version.get('version_name', '') for version in versions]
            version_str = f"[{', '.join(version_names)}]" if version_names else ""
            
            detail = f"{product.get('product_name', '')}({product.get('form_name', '')}) - {product.get('price_area', '')}{version_str}"
            product_details.append(detail)
        
        contract_record['产品详情'] = '; '.join(product_details)
        
        csv_data.append(contract_record)
        
        # 显示进度
        if (i + 1) % 100 == 0 or (i + 1) == len(contracts):
            print(f"已处理 {i + 1}/{len(contracts)} 条记录")
    
    return csv_data

def save_to_csv(data, filename='all_contracts_export.csv'):
    """
    将数据保存为CSV文件
    """
    if not data:
        print("没有数据可保存")
        return
    
    # 定义CSV列名（按字典中的键顺序）
    fieldnames = [
        '合同ID2', 'CRM合同ID2', '项目ID', '项目名称', '合同名称', '客户公司名称', 
        '客户行业', '客户地区', '客户区域组', '签约日期', '项目金额', '项目金额区间',
        '项目类型', '合同签署类型', '已开票总金额', '已付款金额', '确认总金额', 
        '合同公司名称', '产品信息', '产品详情'
    ]
    
    # 写入CSV文件
    with open(filename, 'w', newline='', encoding='utf-8-sig') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    
    print(f"合同数据已保存到 {filename}，共 {len(data)} 条记录")

def load_json_from_file(filename):
    """
    从文件加载JSON数据
    """
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"文件 {filename} 不存在")
        return None
    except json.JSONDecodeError as e:
        print(f"JSON解析错误: {e}")
        return None

def main():
    # 检查命令行参数
    if len(sys.argv) > 1:
        json_filename = sys.argv[1]
    else:
        json_filename = 'contracts.json'  # 默认文件名
    
    print(f"正在从 {json_filename} 加载数据...")
    
    # 检查文件是否存在
    if not os.path.exists(json_filename):
        print(f"未找到 {json_filename} 文件")
        print("请提供包含合同数据的JSON文件")
        print("使用方法: python process_contracts_from_json.py <json文件路径>")
        return
    
    # 加载JSON数据
    json_data = load_json_from_file(json_filename)
    
    if json_data:
        # 提取合同数据
        print("开始提取合同数据...")
        extracted_data = extract_all_contracts_detailed(json_data)
        
        if extracted_data:
            # 生成输出文件名
            base_name = os.path.splitext(json_filename)[0]
            output_filename = f"{base_name}_export.csv"
            
            # 保存为CSV
            save_to_csv(extracted_data, output_filename)
            
            # 显示统计信息
            print(f"\\n处理完成！总共处理了 {len(extracted_data)} 条合同记录")
            
            # 显示前几条记录作为预览
            print("\\n前5条合同记录预览:")
            print("-" * 50)
            for i, contract in enumerate(extracted_data[:5]):
                print(f"{i+1}. {contract['项目名称']}")
                print(f"   客户: {contract['客户公司名称']}")
                print(f"   行业: {contract['客户行业']}")
                print(f"   地区: {contract['客户地区']}")
                print(f"   产品: {contract['产品信息']}")
                print()
        else:
            print("未能提取到合同数据")
    else:
        print("无法加载JSON数据")

if __name__ == "__main__":
    main()