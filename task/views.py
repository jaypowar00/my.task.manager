# Stdlib
from datetime import datetime

# Third-party
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated

# Project/local
from task.models import Task
from task.serializers import TaskSerializer
from user.models import User
from config.utils.validators import validate_max_lengths


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def add_task(request):
	user: User = request.user
	name = request.data.get('name')
	description = request.data.get('description')
	due_date = request.data.get('due_date')
	# Check for missing fields
	missing = [k for k, v in {'name': name, 'description': description, 'due_date': due_date}.items() if not v]
	if missing:
		return Response({
			'status': False,
			'message': f"Couldn't add task. Missing data for fields: {', '.join(missing)}"
		})
	# Validate lengths
	is_valid, error_response = validate_max_lengths(request.data, {'name': 100, 'description': 250})
	if not is_valid:
		return error_response
	dt_object = datetime.fromisoformat(due_date.replace('Z', '+00:00'))
	task = Task(
		name=name,
		description=description,
		user=user,
		due_date=dt_object
	)
	task.save()
	task_ser = TaskSerializer(task).data
	return Response({
		'status': True,
		'task': task_ser
	})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def delete_task(request):
	user: User = request.user
	task_id = request.data.get('task_id')
	if not task_id:
		return Response({
			'status': False,
			'message': "Couldn't delete task. Missing task task_id in request"
		})
	try:
		task = Task.objects.get(id=task_id, user=user).delete()
	except Task.DoesNotExist:
		return Response({
			'status': False,
			'message': "Couldn't delete task. Task not found"
		})
	return Response({
		'status': True,
		'message': 'task deleted'
	})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def fetch_tasks(request):
	user: User = request.user
	tasks = Task.objects.filter(user=user)
	tasks_ser = TaskSerializer(tasks, many=True).data
	return Response({
		'status': True,
		'tasks': tasks_ser
	})