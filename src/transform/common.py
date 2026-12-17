from pathlib import Path
import pandas as pd
import json
from logs.logger_config import my_logger

logger = my_logger(__name__)

def read_file(file_path, file_type):
    path=Path(file_path)
    if not path.exists():
        raise FileNotFoundError(file_path)

    if path.stat().st_size==0:
        return pd.DataFrame()

    if file_type=='json':
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        if isinstance(data, list):
            df = pd.json_normalize(data)

        elif isinstance(data, dict):
            df = pd.DataFrame([data])

        else:
            raise ValueError('Cấu trúc JSON không được hỗ trợ')

    elif file_type=='jsonl':
        df=pd.read_json(file_path, lines=True)

    else:
        raise ValueError('File này không đọc được')

    return df

def validate_job_data(df, source_name):
    required_columns = ['job_id', 'job_title']

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f'{source_name}: Missing columns {missing_columns}'
        )

    missing_job_id = (
        df['job_id'].isna() |
        df['job_id'].str.strip().eq('')
    )

    missing_job_title = (
        df['job_title'].isna() |
        df['job_title'].str.strip().eq('')
    )

    duplicate_job_id = df['job_id'].duplicated(keep=False)

    report = {
        'source': source_name,
        'total_rows': len(df),
        'missing_job_id': missing_job_id.sum(),
        'missing_job_title': missing_job_title.sum(),
        'duplicate_job_id': duplicate_job_id.sum()
    }

    print(report)

    return df.loc[~(missing_job_id | missing_job_title)].copy()

EXPECTED_DTYPES = {
    'job_id': 'string',
    'job_title': 'string',
    'company': 'string',
    'location': 'string',
    'salary_raw': 'string',
    'min_salary': 'Float64',
    'max_salary': 'Float64',
    'salary_currency': 'string',
    'salary_period': 'string',
    'salary_type': 'string',
    'updated_date': 'datetime64[ns]',
    'job_categories': 'string'
}


def inspect_dataframe(df, source_name):

    logger.info(
        '%s - Rows: %s, Columns: %s',
        source_name, len(df), len(df.columns)
    )

    logger.info(
        '%s - Memory usage: %.2f KB',
        source_name,
        df.memory_usage(deep=True).sum() / 1024
    )

    logger.info(
        '%s - Data types:\n%s',
        source_name,
        df.dtypes.to_string()
    )

    return df.info()


def validate_schema(df, source_name):
    missing_columns = (
        set(EXPECTED_DTYPES) - set(df.columns)
    )

    unexpected_columns = (
        set(df.columns) - set(EXPECTED_DTYPES)
    )

    dtype_mismatch = {
        col: {
            'expected': expected_dtype,
            'actual': str(df[col].dtype)
        }
        for col, expected_dtype in EXPECTED_DTYPES.items()
        if col in df.columns
        and str(df[col].dtype) != expected_dtype
    }

    report = {
        'source': source_name,
        'missing_columns': sorted(missing_columns),
        'unexpected_columns': sorted(unexpected_columns),
        'dtype_mismatch': dtype_mismatch
    }

    if missing_columns or unexpected_columns or dtype_mismatch:
        logger.warning('%s - Schema validation failed: %s',
                       source_name, report)
    else:
        logger.info('%s - Schema validation passed', source_name)

    return report

def validate_salary_data(df, source_name):
    """
    Kiểm tra tính hợp lệ của dữ liệu lương.
    Không tự động xóa hoặc sửa dữ liệu.
    """

    required_columns = [
        'min_salary',
        'max_salary',
        'salary_type',
        'salary_period',
        'salary_currency'
    ]

    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(
            f'{source_name} - Missing columns: {missing_columns}'
        )

    min_salary = df['min_salary']
    max_salary = df['max_salary']

    salary_type = (
        df['salary_type'].astype('string').str.strip()
    )

    salary_period = (
        df['salary_period'].astype('string').str.strip()
    )

    salary_currency = (
        df['salary_currency'].astype('string').str.strip()
    )

    checks = {
        'negative_min_salary': (
            min_salary.lt(0).fillna(False)
        ),

        'negative_max_salary': (
            max_salary.lt(0).fillna(False)
        ),

        'invalid_salary_range': (
            min_salary.notna()
            & max_salary.notna()
            & min_salary.gt(max_salary).fillna(False)
        ),

        'missing_salary_period': (
            (salary_period.isna() | salary_period.eq(''))
            & salary_type.ne('negotiable')
        ),

        'missing_salary_currency': (
            (min_salary.notna() | max_salary.notna())
            & (salary_currency.isna() | salary_currency.eq(''))
        )
    }

    report = {
        'source': source_name,
        'total_rows': len(df)
    }

    for check_name, condition in checks.items():
        report[check_name] = int(condition.sum())

    logger.info('%s - Salary validation: %s',
                source_name, report)

    return checks

def validate_categories(df, source_name):
    """
    Kiểm tra job_categories có bị thiếu hoặc rỗng không.
    """

    if 'job_categories' not in df.columns:
        raise ValueError(
            f'{source_name} - Missing job_categories column'
        )

    categories = (
        df['job_categories'].astype('string').str.strip()
    )

    missing_categories = (
        categories.isna() | categories.eq('')
    )

    report = {
        'source': source_name,
        'total_rows': len(df),
        'missing_categories': int(missing_categories.sum())
    }

    logger.info('%s - Category validation: %s',
                source_name, report)

    return missing_categories

def validate_data_quality(df, source_name):
    schema_report = validate_schema(df, source_name)

    salary_checks = validate_salary_data(df, source_name)

    category_checks = validate_categories(df, source_name)

    return {
        'schema': schema_report,
        'salary': salary_checks,
        'categories': category_checks
    }
