import json
import os

from dotenv import load_dotenv
import pandas

load_dotenv()


SURVEY_DATA_FNAME = os.getenv("SUVREY_FILE")


def process_qsf_blocks(block_element):
    """
    This structure allows us to map QID's to blocks with labels

    the labels and QIDs can be used to link the question to the responses
    """

    blocks = block_element["Payload"]

    processed_blocks = {}
    qid2block = {}

    for b_i, b in blocks.items():

        b_type = b["Type"]

        if b_type == "Trash":
            continue

        processed_b = {}

        b_id = b["Description"]
        processed_b["description"] = b_id

        # checked and all block elements have type = "Question"
        processed_b["QIDS"] = [b_ele["QuestionID"] for b_ele in b["BlockElements"]]

        for qid in processed_b["QIDS"]:

            if qid in qid2block:
                print(f"that's bad: {qid} question duplicated")

            qid2block[qid] = b_i

        if b_id in processed_blocks:
            print(f"that's bad: {b_id} block duplicated")

        processed_blocks[b_id] = processed_b

    return processed_blocks, qid2block


def proceses_qsf():

    survey_qsf = "data/Explainable_AI_Thesis_Survey.qsf"

    with open(survey_qsf, "r") as f_in:
        survey = json.load(f_in)

    elements = survey["SurveyElements"]

    # find block structure
    for ele in elements:
        attribute = ele["PrimaryAttribute"]

        if attribute != "Survey Blocks":
            continue

        processed_blocks, qid2block = process_qsf_blocks(ele)

        break

    return processed_blocks, qid2block


def make_column2block(survey_data, qid2block):

    columns = survey_data.columns.to_list()

    # make mapping between columns and question blocks
    column2block = {}
    for column_name in columns:

        QID = column_name[2]

        # if it's not a QID column no mapping
        index = QID.find("QID")

        if index == -1:
            column2block[column_name] = None
            continue

        # most QIDs are 3 digits
        QID = QID[index : index + 6]

        # some QIDs are 2 digits
        if not QID[-1].isdigit():
            QID = QID[:-1]

        if QID not in qid2block:
            column2block[column_name] = qid2block[QID]

    return column2block


def seperate_responses(processed_blocks, qid2block):

    survey_data = pandas.read_csv(SURVEY_DATA_FNAME, header=[0, 1, 2])

    column2block = make_column2block(survey_data, qid2block)

    exit()

    for response in survey_data.iterrows():

        response = response[1]

        for k, v in response.items():

            print()
            print(k)
            print(v)
            print()

        exit()


def main():

    processed_blocks, qid2block = proceses_qsf()

    with open("./processed_blocks.json", "w") as f_out:
        json.dump(processed_blocks, f_out, indent=2)

    seperate_responses(processed_blocks, qid2block)


if __name__ == "__main__":
    main()
