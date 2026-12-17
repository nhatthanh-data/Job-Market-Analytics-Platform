import pandas as pd
import re
from src.transform.common import validate_job_data, inspect_dataframe, validate_data_quality

def rename_columns(df):
    mapping = {
        'id': 'job_id',
        'vi_tri_tuyen_dung': 'job_title',
        'cong_ty': 'company',
        'dia_diem': 'location',
        'luong': 'salary_raw',
        'ngay_cap_nhat': 'updated_date',
        'linh_vuc': 'job_categories'
    }
    return df.rename(columns=mapping)


def clean_text(series):
    return (
        series.astype('string')
        .str.replace(r'\s+', ' ', regex=True)
        .str.strip()
        .replace('', pd.NA)
    )


def clean_categories(series):
    def normalize_category(value):
        if value is None or value is pd.NA:
            return pd.NA

        if isinstance(value, list):
            raw_categories = value
        elif isinstance(value, str):
            raw_categories = [value]
        else:
            return pd.NA

        categories = []

        for item in raw_categories:
            if item is None or item is pd.NA:
                continue

            # Chuẩn hóa khoảng trắng
            item = re.sub(r'\s+', ' ', str(item)).strip()

            if not item:
                continue

            # Tách danh mục bằng dấu / và dấu ,
            sub_categories = re.split(r'[/,]', item)

            for category in sub_categories:
                category = category.strip()

                if category and category not in categories:
                    categories.append(category)

        return ', '.join(categories) if categories else pd.NA

    return series.apply(normalize_category).astype('string')


def clean_salary(series):
    return (
        series.astype('string')
        .str.replace(r'\s+', ' ', regex=True)
        .str.strip()
        .str.replace(r'^Lương:\s*', '', regex=True, flags=re.IGNORECASE)
        .replace('', pd.NA)
    )


def parse_number(number_text):
    """
    Chuyển số trong chuỗi lương về float.
    Hỗ trợ dạng thường gặp: 20,5; 1.000; 1,000; 1.000,5; 1,000.5.
    """
    value = str(number_text).strip()

    if ',' in value and '.' in value:
        if value.rfind(',') > value.rfind('.'):
            # Ví dụ kiểu Việt Nam: 1.000,5
            value = value.replace('.', '').replace(',', '.')
        else:
            # Ví dụ kiểu Anh/Mỹ: 1,000.5
            value = value.replace(',', '')
    elif ',' in value:
        parts = value.split(',')
        if len(parts[-1]) == 3 and len(parts) > 1:
            value = ''.join(parts)
        else:
            value = value.replace(',', '.')
    elif '.' in value:
        parts = value.split('.')
        if len(parts[-1]) == 3 and len(parts) > 1:
            value = ''.join(parts)

    return float(value)


def parse_salary(value):
    result = {
        'min_salary': pd.NA,
        'max_salary': pd.NA,
        'salary_currency': pd.NA,
        'salary_period': pd.NA,
        'salary_type': pd.NA
    }

    if pd.isna(value):
        return pd.Series(result)

    text = str(value).strip().lower()
    if not text:
        return pd.Series(result)

    # 1. Kiểu lương thỏa thuận / cạnh tranh.
    negotiable_terms = ('cạnh tranh', 'thương lượng', 'thỏa thuận', 'negotiable')
    if any(term in text for term in negotiable_terms):
        result['salary_type'] = 'negotiable'
        return pd.Series(result)

    # 2. Chu kỳ lương: chỉ điền khi chuỗi thể hiện rõ.
    if re.search(r'/(?:tháng)|\btháng\b|\bmonthly\b|\bper month\b', text):
        result['salary_period'] = 'monthly'
    elif re.search(r'/(?:năm|year)|\bnăm\b|\byear\b|\byearly\b|\bannually\b|\bper year\b', text):
        result['salary_period'] = 'yearly'
    elif re.search(r'/(?:giờ)|\bgiờ\b|\bhourly\b|\bper hour\b', text):
        result['salary_period'] = 'hourly'
    elif re.search(r'/(?:ngày)|\bngày\b|\bdaily\b|\bper day\b', text):
        result['salary_period'] = 'daily'
    elif re.search(r'\btriệu\b|\btr\b', text):
        result['salary_period'] = 'monthly'

    # 3. Xác định tiền tệ và hệ số quy đổi.
    if 'usd' in text or '$' in text:
        result['salary_currency'] = 'USD'
        multiplier = 1
    elif any(token in text for token in ('vnd', 'vnđ', '₫', 'triệu')) or re.search(r'(?<=\d)tr\b', text):
        result['salary_currency'] = 'VND'
        if re.search(r'\btriệu\b|(?<=\d)tr\b|₫', text):
            multiplier = 1_000_000
        else:
            multiplier = 1
    else:
        # Không đoán tiền tệ nếu nguồn không ghi rõ.
        return pd.Series(result)

    # 4. Trích xuất các con số.
    normalized = text

    # Với USD, dấu phẩy trong 1,000 thường là phân cách hàng nghìn.
    if result['salary_currency'] == 'USD':
        normalized = re.sub(r'(?<=\d),(?=\d{3}(?:\D|$))', '', normalized)

    number_strings = re.findall(r'\d+(?:[.,]\d+)*', normalized)

    if not number_strings:
        return pd.Series(result)

    try:
        values = [parse_number(number) * multiplier for number in number_strings]
    except ValueError:
        return pd.Series(result)

    # 5. Phân loại kiểu biểu diễn lương.
    if any(term in text for term in ('lên đến', 'tối đa', 'up to', 'at most')):
        result['max_salary'] = values[-1]
        result['salary_type'] = 'up_to'
    elif any(term in text for term in ('trên ', 'hơn ', 'above ', 'over ')) or (
        'từ ' in text and 'trở lên' in text
    ):
        result['min_salary'] = values[0]
        result['salary_type'] = 'above'
    elif len(values) >= 2:
        result['min_salary'] = min(values[0], values[1])
        result['max_salary'] = max(values[0], values[1])
        result['salary_type'] = 'range'
    elif len(values) == 1:
        result['min_salary'] = values[0]
        result['max_salary'] = values[0]
        result['salary_type'] = 'fixed'

    return pd.Series(result)


def clean_date(series):
    return pd.to_datetime(
        series,
        format='%d-%m-%Y',
        errors='coerce'
    )

def transform_careerviet(df):
    df = rename_columns(df)

    text_columns = [
        'job_id',
        'job_title',
        'company',
        'location'
    ]
    for col in text_columns:
        df[col] = clean_text(df[col])

    df['job_categories'] = clean_categories(df['job_categories'])
    df['salary_raw'] = clean_salary(df['salary_raw'])

    salary_columns = df['salary_raw'].apply(parse_salary)
    df = pd.concat([df, salary_columns], axis=1)

    df['min_salary'] = pd.to_numeric(df['min_salary'], errors='coerce').astype('Float64')
    df['max_salary'] = pd.to_numeric(df['max_salary'], errors='coerce').astype('Float64')
    df['salary_currency'] = df['salary_currency'].astype('string')
    df['salary_period'] = df['salary_period'].astype('string')
    df['salary_type'] = df['salary_type'].astype('string')

    df['updated_date'] = clean_date(df['updated_date'])
    df = df.drop_duplicates(subset=['job_id'], keep='first')
    df=validate_job_data(df, 'careerviet')
    inspect_dataframe(df, 'careerviet')
    validate_data_quality(df, 'careerviet')

    columns = [
        'job_id',
        'job_title',
        'company',
        'location',
        'salary_raw',
        'min_salary',
        'max_salary',
        'salary_currency',
        'salary_period',
        'salary_type',
        'updated_date',
        'job_categories'
    ]
    return df[columns]
