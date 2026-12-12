"""Interactive inventory CLI using the same database as the Flask dashboard."""
from inventory import Inventory
from product import Product, FIELDS, export_to_excel, filter_products, totals


def prompt_product(existing=None):
    values = {}
    for field in FIELDS:
        if existing and field == 'type_number':
            values[field] = existing.type_number
            continue
        previous = str(getattr(existing, field)) if existing else ''
        answer = input(f'{field.replace("_", " ").capitalize()}' +
                       (f' [{previous}]' if existing else '') + ': ').strip()
        values[field] = answer or previous
    return Product(**values)


def show(products):
    for p in products:
        print(f'{p.type_number:15} {p.name:25} {p.location:20} {p.taxable_value:>12.2f}')
    summary = totals(products)
    print(f"{summary['count']} records | Before tax: {summary['before_tax']:.2f} | Including tax: {summary['after_tax']:.2f}")


def main():
    inventory = Inventory()
    while True:
        print('\nDigiteam Inventory | 1 Add | 2 Modify | 3 Delete | 4 Search | 5 Excel | 6 List/sort | 7 Exit')
        choice = input('Choice: ').strip()
        try:
            if choice == '1':
                inventory.add(prompt_product())
                print('Saved.')
            elif choice in ('2', '3'):
                identifier = input('Type number: ').strip()
                product = inventory.get(identifier)
                if not product:
                    print('Product not found.')
                elif choice == '2':
                    inventory.update(identifier, prompt_product(product))
                    print('Updated.')
                elif input(f'Delete {product.name}? [y/N]: ').lower() == 'y':
                    inventory.delete(identifier)
                    print('Deleted.')
            elif choice == '4':
                show(filter_products(inventory.list(), input('Search: ')))
            elif choice == '5':
                filename = inventory.filename.parent / 'inventory_export.xlsx'
                export_to_excel(inventory.list(), filename)
                print(f'Exported {filename}')
            elif choice == '6':
                show(filter_products(inventory.list(), sort=input('Sort (name/location/project/value/purchase): ')))
            elif choice == '7':
                break
            else:
                print('Invalid choice.')
        except (ValueError, KeyError) as error:
            print(error)


if __name__ == '__main__':
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print('\nGoodbye.')
