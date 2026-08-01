class Validator:

    @staticmethod
    def check_missing(df, sheet_name):

        if df.isnull().values.any():

            print(df[df.isnull().any(axis=1)])

            raise ValueError(
                f"{sheet_name} contains missing values."
            )

        print(f"✓ {sheet_name}: No missing values")


    @staticmethod
    def check_duplicate_columns(df, sheet_name):

        if df.columns.duplicated().any():

            raise ValueError(
                f"{sheet_name} contains duplicate columns."
            )

        print(f"✓ {sheet_name}: No duplicate columns")


    @staticmethod
    def validate_dataframe(df, sheet_name):

        Validator.check_missing(df, sheet_name)

        Validator.check_duplicate_columns(df, sheet_name)

        print(f"✓ {sheet_name}: Validation Passed\n")