def rows_like_columns(quilt):
    rows = Counter({tuple(row) for row in quilt})
    # zip(*quilt) reads the grid column by column.
    return sum(rows[column] for column in zip(*quilt))
