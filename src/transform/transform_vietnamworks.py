import pandas as pd
import re
from pathlib import Path
from src.transform.common import validate_job_data, inspect_dataframe, validate_data_quality

def select_columns(df):
    columns = [
        'jobId',
        'jobTitle',
        'companyName',
        'address',
        'prettySalary',
        'approvedOn',
        'industriesV3',
        'salaryMin',
        'salaryMax',
        'salaryCurrency',
        'salaryPeriodId'
    ]

    missing_columns = [col for col in columns if col not in df.columns]
    if missing_columns:
        raise ValueError(f'Thiếu các cột: {missing_columns}')

    return df[columns].copy()


def rename_columns(df):
    mapping = {
        'jobId': 'job_id',
        'jobTitle': 'job_title',
        'companyName': 'company',
        'address': 'location',
        'prettySalary': 'salary_raw',
        'approvedOn': 'updated_date',
        'industriesV3': 'job_categories',
        'salaryMin': 'min_salary',
        'salaryMax': 'max_salary',
        'salaryCurrency': 'salary_currency',
        'salaryPeriodId': 'salary_period'
    }
    return df.rename(columns=mapping)


def clean_text(series):
    return (
        series.astype('string')
        .str.replace(r'\s+', ' ', regex=True)
        .str.strip()
        .replace('', pd.NA)
    )


def clean_salary(series):
    return clean_text(series)


def clean_salary_number(series):
    # VietnamWorks dùng 0 cho một số trường hợp không công bố mức lương.
    result = pd.to_numeric(series, errors='coerce')
    return result.mask(result.eq(0)).astype('Float64')


def clean_date(series):
    return (
        pd.to_datetime(series, errors='coerce', utc=True)
        .dt.tz_convert('Asia/Ho_Chi_Minh')
        .dt.tz_localize(None)
        .dt.normalize()
    )


def clean_categories(series):
    def extract_categories(value):
        if not isinstance(value, list):
            return pd.NA

        categories = []

        for item in value:
            if not isinstance(item, dict):
                continue

            category = item.get('industryV3NameVI')

            if not category:
                continue

            # Tách các danh mục bằng dấu /
            sub_categories = str(category).split('/')

            for sub_category in sub_categories:
                sub_category = sub_category.strip()

                if sub_category and sub_category not in categories:
                    categories.append(sub_category)

        return ', '.join(categories) if categories else pd.NA

    return series.apply(extract_categories).astype('string')


def clean_salary_period(series):
    # Theo dữ liệu VietnamWorks đã kiểm tra: 1 = monthly, 2 = yearly.
    period_mapping = {
        1: 'monthly',
        2: 'yearly'
    }

    return (
        pd.to_numeric(series, errors='coerce')
        .map(period_mapping)
        .astype('string')
    )


def classify_salary_type(row):
    """
    Phân loại kiểu công bố lương, không phải chu kỳ trả lương.
    Ưu tiên nội dung salary_raw; dùng min/max làm thông tin bổ trợ.
    """
    raw = row.get('salary_raw')
    min_salary = row.get('min_salary')
    max_salary = row.get('max_salary')

    text = '' if pd.isna(raw) else str(raw).strip().lower()

    negotiable_terms = ('thương lượng', 'thỏa thuận', 'cạnh tranh', 'negotiable')
    if any(term in text for term in negotiable_terms):
        return 'negotiable'

    if any(term in text for term in ('lên đến', 'tối đa', 'up to', 'at most')):
        return 'up_to'

    if any(term in text for term in ('trên ', 'từ ', 'above ', 'over ')):
        return 'above'

    has_min = pd.notna(min_salary)
    has_max = pd.notna(max_salary)

    if has_min and has_max:
        return 'fixed' if min_salary == max_salary else 'range'

    # Chỉ phân loại fixed khi nội dung hiển thị có một mức lương cụ thể.
    # Không tự suy luận above/up_to chỉ từ một đầu min/max bị thiếu.
    numbers = re.findall(r'\d+(?:[.,]\d+)?', text)
    if len(numbers) == 1 and (has_min or has_max):
        return 'fixed'

    return pd.NA


def transform_vietnamworks(df):
    df = select_columns(df)
    df = rename_columns(df)

    df['job_id'] = clean_text(df['job_id'])
    df['job_title'] = clean_text(df['job_title'])
    df['company'] = clean_text(df['company'])
    df['location'] = clean_text(df['location'])

    df['salary_raw'] = clean_salary(df['salary_raw'])
    df['min_salary'] = clean_salary_number(df['min_salary'])
    df['max_salary'] = clean_salary_number(df['max_salary'])
    df['salary_currency'] = clean_text(df['salary_currency'])
    df['salary_period'] = clean_salary_period(df['salary_period'])

    df['updated_date'] = clean_date(df['updated_date'])
    df['job_categories'] = clean_categories(df['job_categories'])

    df['salary_type'] = df.apply(classify_salary_type, axis=1).astype('string')
    negotiable_mask = df['salary_type'].eq('negotiable')
    df.loc[
        negotiable_mask,
        ['salary_currency', 'salary_period']
    ] = pd.NA

    df = df.drop_duplicates(subset=['job_id'], keep='first')
    df=validate_job_data(df, 'vietnamworks')
    inspect_dataframe(df, 'vietnamworks')
    validate_data_quality(df, 'Vietnamworks')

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
