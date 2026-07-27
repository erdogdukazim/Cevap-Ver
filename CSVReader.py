import csv

class CSVReader:
    def __init__(self, file_path):
        self.file_path = file_path
        self.data = []

    def read_csv(self) -> None:
        try:
            with open(self.file_path, mode='r', newline='', encoding='utf-8') as file:
                reader = csv.reader(file)
                self.data = [[cell.strip() for cell in row] for row in reader]  # Trim whitespaces
        except FileNotFoundError:
            print(f"Error: File '{self.file_path}' not found.")
        except Exception as e:
            print(f"An error occurred: {e}")

    def get_data(self) -> list:
        return self.data

if __name__ == "__main__":
    # Example usage
    csv_reader = CSVReader('sorular.csv')
    csv_reader.read_csv()
    data = csv_reader.get_data()
    for row in data:
        print(row)