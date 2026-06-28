import json
import os

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import (
    Reporter,
    Issue,
    CriticalIssue,
    LowPriorityIssue
)


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REPORTERS_FILE = os.path.join(BASE_DIR, 'reporters.json')

ISSUES_FILE = os.path.join(BASE_DIR, 'issues.json')


def read_json_file(file_path):

    with open(file_path, 'r') as file:
        return json.load(file)


def write_json_file(file_path, data):

    with open(file_path, 'w') as file:
        json.dump(data, file, indent=4)


@csrf_exempt
def reporters_view(request):

    if request.method == 'POST':

        try:
            data = json.loads(request.body)

            reporter = Reporter(
                id=data['id'],
                name=data['name'],
                email=data['email'],
                team=data['team']
            )

            reporter.validate()

            reporters = read_json_file(REPORTERS_FILE)

            reporters.append(reporter.to_dict())

            write_json_file(REPORTERS_FILE, reporters)

            return JsonResponse(
                reporter.to_dict(),
                status=201
            )

        except ValueError as e:

            return JsonResponse(
                {'error': str(e)},
                status=400
            )

    elif request.method == 'GET':

        reporters = read_json_file(REPORTERS_FILE)

        reporter_id = request.GET.get('id')

        if reporter_id:

            for reporter in reporters:

                if reporter['id'] == int(reporter_id):

                    return JsonResponse(
                        reporter,
                        status=200
                    )

            return JsonResponse(
                {'error': 'Reporter not found'},
                status=404
            )

        return JsonResponse(
            reporters,
            safe=False,
            status=200
        )


@csrf_exempt
def issues_view(request):

    if request.method == 'POST':

        try:
            data = json.loads(request.body)

            if data['priority'] == 'critical':

                issue = CriticalIssue(
                    id=data['id'],
                    title=data['title'],
                    description=data['description'],
                    status=data['status'],
                    priority=data['priority'],
                    reporter_id=data['reporter_id']
                )

            elif data['priority'] == 'low':

                issue = LowPriorityIssue(
                    id=data['id'],
                    title=data['title'],
                    description=data['description'],
                    status=data['status'],
                    priority=data['priority'],
                    reporter_id=data['reporter_id']
                )

            else:

                issue = Issue(
                    id=data['id'],
                    title=data['title'],
                    description=data['description'],
                    status=data['status'],
                    priority=data['priority'],
                    reporter_id=data['reporter_id']
                )

            issue.validate()

            issues = read_json_file(ISSUES_FILE)

            response_data = issue.to_dict()

            response_data['message'] = issue.describe()

            issues.append(response_data)

            write_json_file(ISSUES_FILE, issues)

            return JsonResponse(
                response_data,
                status=201
            )

        except ValueError as e:

            return JsonResponse(
                {'error': str(e)},
                status=400
            )

    elif request.method == 'GET':

        issues = read_json_file(ISSUES_FILE)

        issue_id = request.GET.get('id')

        status_filter = request.GET.get('status')

        if issue_id:

            for issue in issues:

                if issue['id'] == int(issue_id):

                    return JsonResponse(
                        issue,
                        status=200
                    )

            return JsonResponse(
                {'error': 'Issue not found'},
                status=404
            )

        if status_filter:

            filtered_issues = []

            for issue in issues:

                if issue['status'] == status_filter:
                    filtered_issues.append(issue)

            return JsonResponse(
                filtered_issues,
                safe=False,
                status=200
            )

        return JsonResponse(
            issues,
            safe=False,
            status=200
        )